using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.GPU;

public class GpuCollector : CollectorBase
{
    public override string Name => "GPU";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                using var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_VideoController");
                var gpus = searcher.Get().Cast<ManagementObject>().ToList();

                signals.Add(_normalizer.CreateSignal("gpu_count", gpus.Count, "count", "WMI"));

                for (int i = 0; i < gpus.Count; i++)
                {
                    var gpu = gpus[i];
                    var prefix = $"gpu_{i}";

                    var name = gpu["Name"]?.ToString() ?? "Unknown";
                    var driverVersion = gpu["DriverVersion"]?.ToString() ?? "Unknown";
                    var driverDate = gpu["DriverDate"]?.ToString() ?? "Unknown";
                    var status = gpu["Status"]?.ToString() ?? "Unknown";
                    var videoProcessor = gpu["VideoProcessor"]?.ToString() ?? "Unknown";
                    var pnpDeviceId = gpu["PNPDeviceID"]?.ToString() ?? "Unknown";

                    signals.Add(_normalizer.CreateSignal($"{prefix}_name", name, "string", "WMI"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_driver_version", driverVersion, "string", "WMI"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_driver_date", driverDate, "string", "WMI"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_status", status, "string", "WMI"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_video_processor", videoProcessor, "string", "WMI"));
                    signals.Add(_normalizer.CreateSignal($"{prefix}_pnp_device_id", pnpDeviceId, "string", "WMI"));

                    if (gpu["AdapterRAM"] != null)
                    {
                        var adapterRam = Convert.ToInt64(gpu["AdapterRAM"]);
                        signals.Add(_normalizer.CreateSizeSignal($"{prefix}_ram_bytes", adapterRam, "WMI"));
                    }
                    else
                    {
                        signals.Add(_normalizer.CreateSizeSignal($"{prefix}_ram_bytes", 0, "WMI", 0.4));
                    }

                    if (gpu["CurrentRefreshRate"] != null)
                    {
                        var refreshRate = Convert.ToInt32(gpu["CurrentRefreshRate"]);
                        signals.Add(_normalizer.CreateNumericSignal($"{prefix}_refresh_rate_hz", refreshRate, "Hz", "WMI"));
                    }
                }

                var primaryName = gpus.FirstOrDefault()?["Name"]?.ToString() ?? "Unknown";
                signals.Add(_normalizer.CreateSignal("gpu_primary_name", primaryName, "string", "WMI"));
            }
            catch (Exception ex)
            {
                Console.WriteLine($"GPU collector error: {ex.Message}");
                signals.Add(_normalizer.CreateSignal("gpu_count", 0, "count", "WMI", 0.3));
                signals.Add(_normalizer.CreateSignal("gpu_primary_name", "Unknown", "string", "WMI", 0.3));
            }

            return signals;
        });
    }
}
