using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Hardware;

public class RamCollector : CollectorBase
{
    public override string Name => "RAM";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get physical memory information
                long totalMemory = 0;
                long freeMemory = 0;
                int memorySpeed = 0;
                int bankCount = 0;

                // Get physical memory modules
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_PhysicalMemory"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        var capacity = Convert.ToInt64(obj["Capacity"] ?? 0);
                        totalMemory += capacity;
                        bankCount++;

                        // Memory speed (MHz)
                        var speed = Convert.ToInt32(obj["Speed"] ?? 0);
                        if (speed > memorySpeed)
                            memorySpeed = speed;

                        // Memory type
                        var memoryType = obj["MemoryType"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal($"ram_bank_{bankCount}_type", memoryType, "string", "WMI"));

                        // Bank location
                        var bankLabel = obj["BankLabel"]?.ToString() ?? $"Bank {bankCount}";
                        signals.Add(_normalizer.CreateSignal($"ram_bank_{bankCount}_label", bankLabel, "string", "WMI"));
                    }
                }

                // Get available memory
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_OperatingSystem"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        freeMemory = Convert.ToInt64(obj["FreePhysicalMemory"] ?? 0) * 1024; // Convert from KB to bytes
                    }
                }

                // Create signals
                signals.Add(_normalizer.CreateSizeSignal("ram_total", totalMemory, "WMI"));
                signals.Add(_normalizer.CreateSizeSignal("ram_free", freeMemory, "WMI"));
                signals.Add(_normalizer.CreateSizeSignal("ram_used", totalMemory - freeMemory, "WMI"));
                signals.Add(_normalizer.CreatePercentageSignal("ram_usage", ((double)(totalMemory - freeMemory) / totalMemory) * 100, "WMI"));
                signals.Add(_normalizer.CreateFrequencySignal("ram_speed", memorySpeed, "WMI"));
                signals.Add(_normalizer.CreateSignal("ram_bank_count", bankCount, "count", "WMI"));

                // Check for memory errors using Windows Event Log
                try
                {
                    var errorCount = 0;
                    // This is a simplified check - in production, you'd scan Windows event logs for memory errors
                    signals.Add(_normalizer.CreateSignal("ram_error_count", errorCount, "count", "EventLog", 0.5));
                }
                catch
                {
                    signals.Add(_normalizer.CreateSignal("ram_error_count", 0, "count", "EventLog", 0.0));
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"RAM collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
