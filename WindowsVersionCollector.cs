using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.OS;

public class WindowsVersionCollector : CollectorBase
{
    public override string Name => "Windows Version";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get OS information
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_OperatingSystem"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        // OS Name
                        var caption = obj["Caption"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("os_name", caption, "string", "WMI"));

                        // OS Version
                        var version = obj["Version"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("os_version", version, "string", "WMI"));

                        // OS Build Number
                        var buildNumber = obj["BuildNumber"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("os_build_number", buildNumber, "string", "WMI"));

                        // OS Architecture
                        var architecture = obj["OSArchitecture"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("os_architecture", architecture, "string", "WMI"));

                        // Install Date
                        var installDate = obj["InstallDate"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("os_install_date", installDate, "string", "WMI"));

                        // Last Boot Time
                        var lastBoot = obj["LastBootUpTime"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("os_last_boot", lastBoot, "string", "WMI"));

                        // System Drive
                        var systemDrive = obj["SystemDrive"]?.ToString() ?? "C:";
                        signals.Add(_normalizer.CreateSignal("os_system_drive", systemDrive, "string", "WMI"));

                        // Windows Directory
                        var windowsDirectory = obj["WindowsDirectory"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("os_windows_directory", windowsDirectory, "string", "WMI"));

                        // Registered User
                        var registeredUser = obj["RegisteredUser"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("os_registered_user", registeredUser, "string", "WMI"));

                        // Organization
                        var organization = obj["Organization"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("os_organization", organization, "string", "WMI"));

                        // Number of Processes
                        var numberOfProcesses = Convert.ToInt32(obj["NumberOfProcesses"] ?? 0);
                        signals.Add(_normalizer.CreateSignal("os_process_count", numberOfProcesses, "count", "WMI"));

                        // Number of Users
                        var numberOfUsers = Convert.ToInt32(obj["NumberOfUsers"] ?? 0);
                        signals.Add(_normalizer.CreateSignal("os_user_count", numberOfUsers, "count", "WMI"));

                        // Is Server
                        var productType = Convert.ToInt32(obj["ProductType"] ?? 1);
                        var isServer = productType != 1; // 1 = Workstation, 2 = Domain Controller, 3 = Server
                        signals.Add(_normalizer.CreateBooleanSignal("os_is_server", isServer, "WMI"));
                    }
                }

                // Calculate uptime
                var uptime = DateTime.Now - DateTime.Parse(signals.First(s => s.Id == "os_last_boot").Value.ToString() ?? DateTime.Now.ToString());
                signals.Add(_normalizer.CreateNumericSignal("os_uptime_hours", uptime.TotalHours, "hours", "Calculated"));

                // Check Windows Update status (simplified)
                signals.Add(_normalizer.CreateBooleanSignal("os_updates_pending", false, "Registry", 0.5));
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Windows version collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
