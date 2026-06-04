using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Hardware;

public class StorageCollector : CollectorBase
{
    public override string Name => "Storage";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get physical disks
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_DiskDrive"))
                {
                    int diskIndex = 0;
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        diskIndex++;
                        var prefix = $"storage_disk_{diskIndex}";

                        // Disk model
                        var model = obj["Model"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_model", model, "string", "WMI"));

                        // Disk size
                        var size = Convert.ToInt64(obj["Size"] ?? 0);
                        signals.Add(_normalizer.CreateSizeSignal($"{prefix}_size", size, "WMI"));

                        // Interface type
                        var interfaceType = obj["InterfaceType"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_interface", interfaceType, "string", "WMI"));

                        // Status
                        var status = obj["Status"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_status", status, "string", "WMI"));

                        // Media type
                        var mediaType = obj["MediaType"]?.ToString() ?? "Unknown";
                        var isSSD = mediaType.Contains("SSD") || interfaceType.Contains("NVMe");
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_is_ssd", isSSD, "WMI"));
                    }
                }

                // Get logical disks (volumes)
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_LogicalDisk WHERE DriveType=3"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        var driveLetter = obj["DeviceID"]?.ToString() ?? "";
                        var prefix = $"storage_volume_{driveLetter.Replace(":", "")}";

                        // Volume size
                        var size = Convert.ToInt64(obj["Size"] ?? 0);
                        signals.Add(_normalizer.CreateSizeSignal($"{prefix}_size", size, "WMI"));

                        // Free space
                        var freeSpace = Convert.ToInt64(obj["FreeSpace"] ?? 0);
                        signals.Add(_normalizer.CreateSizeSignal($"{prefix}_free", freeSpace, "WMI"));

                        // Used space percentage
                        if (size > 0)
                        {
                            var usedPercentage = ((double)(size - freeSpace) / size) * 100;
                            signals.Add(_normalizer.CreatePercentageSignal($"{prefix}_usage", usedPercentage, "WMI"));
                        }

                        // File system
                        var fileSystem = obj["FileSystem"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_filesystem", fileSystem, "string", "WMI"));

                        // Volume name
                        var volumeName = obj["VolumeName"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_name", volumeName, "string", "WMI"));
                    }
                }

                // SMART data would require additional libraries or PowerShell commands
                // For now, we'll add a placeholder
                signals.Add(_normalizer.CreateSignal("storage_smart_available", false, "boolean", "WMI", 0.5));
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Storage collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
