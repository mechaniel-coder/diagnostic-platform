using System.Management;
using System.Net;
using System.Net.NetworkInformation;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Network;

public class NetworkCollector : CollectorBase
{
    public override string Name => "Network";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get network adapters
                var adapters = NetworkInterface.GetAllNetworkInterfaces();
                var activeAdapters = adapters.Where(a => 
                    a.OperationalStatus == OperationalStatus.Up && 
                    a.NetworkInterfaceType != NetworkInterfaceType.Loopback).ToList();

                signals.Add(_normalizer.CreateSignal("net_adapter_count", adapters.Length, "count", "NetworkInterface"));
                signals.Add(_normalizer.CreateSignal("net_adapter_active_count", activeAdapters.Count, "count", "NetworkInterface"));

                foreach (var adapter in activeAdapters.Take(3)) // Top 3 active adapters
                {
                    var prefix = $"net_adapter_{adapter.Name.Replace(" ", "_")}";

                    // Adapter details
                    signals.Add(_normalizer.CreateSignal($"{prefix}_type", adapter.NetworkInterfaceType.ToString(), "string", "NetworkInterface"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_status", adapter.OperationalStatus.ToString(), "string", "NetworkInterface"));
                    signals.Add(_normalizer.CreateNumericSignal($"{prefix}_speed_mbps", adapter.Speed / 1_000_000.0, "Mbps", "NetworkInterface"));

                    // Get IP addresses
                    var ipProps = adapter.GetIPProperties();
                    var ipv4 = ipProps.UnicastAddresses.FirstOrDefault(a => a.Address.AddressFamily == System.Net.Sockets.AddressFamily.InterNetwork);
                    var ipv6 = ipProps.UnicastAddresses.FirstOrDefault(a => a.Address.AddressFamily == System.Net.Sockets.AddressFamily.InterNetworkV6);

                    if (ipv4 != null)
                        signals.Add(_normalizer.CreateSignal($"{prefix}_ipv4", ipv4.Address.ToString(), "string", "NetworkInterface"));
                    
                    if (ipv6 != null)
                        signals.Add(_normalizer.CreateSignal($"{prefix}_ipv6", ipv6.Address.ToString(), "string", "NetworkInterface"));

                    // Statistics
                    var stats = adapter.GetIPv4Statistics();
                    signals.Add(_normalizer.CreateSizeSignal($"{prefix}_bytes_sent", stats.BytesSent, "NetworkInterface"));
                    signals.Add(_normalizer.CreateSizeSignal($"{prefix}_bytes_received", stats.BytesReceived, "NetworkInterface"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_errors_received", stats.IncomingPacketsWithErrors, "count", "NetworkInterface"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_errors_sent", stats.OutgoingPacketsWithErrors, "count", "NetworkInterface"));
                }

                // DNS configuration (only from first enabled adapter)
                try
                {
                    using var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_NetworkAdapterConfiguration WHERE IPEnabled=True");
                    var firstAdapter = searcher.Get().Cast<ManagementObject>().FirstOrDefault();
                    if (firstAdapter != null)
                    {
                        var dnsServers = firstAdapter["DNSServerSearchOrder"] as string[];
                        if (dnsServers != null && dnsServers.Length > 0)
                        {
                            signals.Add(_normalizer.CreateSignal("net_dns_primary", dnsServers[0], "string", "WMI"));
                            if (dnsServers.Length > 1)
                                signals.Add(_normalizer.CreateSignal("net_dns_secondary", dnsServers[1], "string", "WMI"));
                        }

                        var dhcpEnabled = Convert.ToBoolean(firstAdapter["DHCPEnabled"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal("net_dhcp_enabled", dhcpEnabled, "WMI"));
                    }
                }
                catch { }

                // Internet connectivity test
                var internetConnected = TestInternetConnectivity().Result;
                signals.Add(_normalizer.CreateBooleanSignal("net_internet_connected", internetConnected, "Ping"));

                // DNS resolution test
                var dnsWorking = TestDnsResolution().Result;
                signals.Add(_normalizer.CreateBooleanSignal("net_dns_working", dnsWorking, "DNS"));

                // Latency test (ping to common DNS)
                var latency = MeasureLatency("8.8.8.8").Result;
                signals.Add(_normalizer.CreateNumericSignal("net_latency_ms", latency, "ms", "Ping"));

                // Check for high packet loss
                var packetLoss = MeasurePacketLoss("8.8.8.8").Result;
                signals.Add(_normalizer.CreatePercentageSignal("net_packet_loss", packetLoss, "Ping"));

                // Firewall status
                try
                {
                    using var searcher = new ManagementObjectSearcher(@"root\StandardCimv2", "SELECT * FROM MSFT_NetFirewallProfile");
                    var firewallEnabled = searcher.Get().Count > 0;
                    signals.Add(_normalizer.CreateBooleanSignal("net_firewall_enabled", firewallEnabled, "WMI"));
                }
                catch
                {
                    signals.Add(_normalizer.CreateBooleanSignal("net_firewall_enabled", false, "WMI", 0.0));
                }

                // Network bottleneck indicators
                var hasNetworkIssues = !internetConnected || !dnsWorking || latency > 100 || packetLoss > 5;
                signals.Add(_normalizer.CreateBooleanSignal("net_has_issues", hasNetworkIssues, "Calculated"));
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Network collector error: {ex.Message}");
            }

            return signals;
        });
    }

    private async Task<bool> TestInternetConnectivity()
    {
        try
        {
            using var ping = new Ping();
            var reply = await ping.SendPingAsync("8.8.8.8", 3000);
            return reply.Status == IPStatus.Success;
        }
        catch
        {
            return false;
        }
    }

    private async Task<bool> TestDnsResolution()
    {
        try
        {
            var addresses = await Dns.GetHostAddressesAsync("www.microsoft.com");
            return addresses.Length > 0;
        }
        catch
        {
            return false;
        }
    }

    private async Task<double> MeasureLatency(string host)
    {
        try
        {
            using var ping = new Ping();
            var reply = await ping.SendPingAsync(host, 3000);
            return reply.Status == IPStatus.Success ? reply.RoundtripTime : -1;
        }
        catch
        {
            return -1;
        }
    }

    private async Task<double> MeasurePacketLoss(string host)
    {
        try
        {
            using var ping = new Ping();
            int attempts = 4;
            int failures = 0;

            for (int i = 0; i < attempts; i++)
            {
                var reply = await ping.SendPingAsync(host, 2000);
                if (reply.Status != IPStatus.Success)
                    failures++;
            }

            return (failures / (double)attempts) * 100;
        }
        catch
        {
            return 100;
        }
    }
}
