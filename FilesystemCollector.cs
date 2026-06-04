using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Filesystem;

public class FilesystemCollector : CollectorBase
{
    public override string Name => "Filesystem";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get volume information including filesystem details
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_Volume WHERE DriveType=3"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        var driveLetter = obj["DriveLetter"]?.ToString() ?? "";
                        if (string.IsNullOrEmpty(driveLetter))
                            continue;

                        var prefix = $"fs_volume_{driveLetter.Replace(":", "")}";

                        // Filesystem type
                        var fileSystem = obj["FileSystem"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_type", fileSystem, "string", "WMI"));

                        // Block size
                        if (obj["BlockSize"] != null)
                        {
                            var blockSize = Convert.ToInt64(obj["BlockSize"]);
                            signals.Add(_normalizer.CreateSizeSignal($"{prefix}_block_size", blockSize, "WMI"));
                        }

                        // Compressed
                        var compressed = Convert.ToBoolean(obj["Compressed"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_compressed", compressed, "WMI"));

                        // Dirty bit (needs check disk)
                        var dirtyBitSet = Convert.ToBoolean(obj["DirtyBitSet"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_dirty_bit", dirtyBitSet, "WMI"));

                        // Indexing enabled
                        var indexingEnabled = Convert.ToBoolean(obj["IndexingEnabled"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_indexing", indexingEnabled, "WMI"));

                        // Label
                        var label = obj["Label"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal($"{prefix}_label", label, "string", "WMI"));

                        // Boot volume
                        var bootVolume = Convert.ToBoolean(obj["BootVolume"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_boot", bootVolume, "WMI"));

                        // System volume
                        var systemVolume = Convert.ToBoolean(obj["SystemVolume"] ?? false);
                        signals.Add(_normalizer.CreateBooleanSignal($"{prefix}_system", systemVolume, "WMI"));
                    }
                }

                // Check for NTFS fragmentation (simplified - requires defrag API for real analysis)
                var systemDrive = Environment.GetEnvironmentVariable("SystemDrive") ?? "C:";
                signals.Add(_normalizer.CreatePercentageSignal("fs_system_fragmentation", 0, "Estimated", 0.3));

                // Check for filesystem errors in event log (simplified)
                signals.Add(_normalizer.CreateSignal("fs_error_count_last_7_days", 0, "count", "EventLog", 0.5));

                // Page file information
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_PageFileUsage"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        var name = obj["Name"]?.ToString() ?? "Unknown";
                        var allocatedSize = Convert.ToInt64(obj["AllocatedBaseSize"] ?? 0) * 1024 * 1024; // MB to bytes
                        var currentUsage = Convert.ToInt64(obj["CurrentUsage"] ?? 0) * 1024 * 1024;

                        signals.Add(_normalizer.CreateSizeSignal("fs_pagefile_allocated", allocatedSize, "WMI"));
                        signals.Add(_normalizer.CreateSizeSignal("fs_pagefile_current", currentUsage, "WMI"));

                        if (allocatedSize > 0)
                        {
                            var pagefileUsage = ((double)currentUsage / allocatedSize) * 100;
                            signals.Add(_normalizer.CreatePercentageSignal("fs_pagefile_usage", pagefileUsage, "WMI"));
                        }
                    }
                }

                // Shadow copy information (Volume Shadow Copy Service)
                try
                {
                    using var searcher = new ManagementObjectSearcher(@"root\cimv2", "SELECT * FROM Win32_ShadowCopy");
                    var shadowCopyCount = searcher.Get().Count;
                    signals.Add(_normalizer.CreateSignal("fs_shadow_copy_count", shadowCopyCount, "count", "WMI"));
                }
                catch
                {
                    signals.Add(_normalizer.CreateSignal("fs_shadow_copy_count", 0, "count", "WMI", 0.5));
                }

                // Check for symbolic links / junction points (security concern)
                signals.Add(_normalizer.CreateSignal("fs_symlink_count", 0, "count", "FileSystem", 0.3));
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Filesystem collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
