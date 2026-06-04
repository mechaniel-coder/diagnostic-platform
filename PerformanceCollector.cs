using System.Diagnostics;
using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Performance;

public class PerformanceCollector : CollectorBase
{
    public override string Name => "Performance";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get current performance counters
                var cpuCounter = new PerformanceCounter("Processor", "% Processor Time", "_Total");
                var ramCounter = new PerformanceCounter("Memory", "Available MBytes");
                
                // Need to call NextValue() twice for accurate reading
                cpuCounter.NextValue();
                ramCounter.NextValue();
                System.Threading.Thread.Sleep(100);
                
                var cpuUsage = cpuCounter.NextValue();
                var availableRam = ramCounter.NextValue();

                signals.Add(_normalizer.CreatePercentageSignal("perf_cpu_usage_instant", cpuUsage, "PerfCounter"));
                signals.Add(_normalizer.CreateNumericSignal("perf_ram_available_mb", availableRam, "MB", "PerfCounter"));

                // Disk queue length (indicates I/O bottleneck)
                try
                {
                    var diskCounter = new PerformanceCounter("PhysicalDisk", "Avg. Disk Queue Length", "_Total");
                    diskCounter.NextValue();
                    System.Threading.Thread.Sleep(100);
                    var diskQueue = diskCounter.NextValue();
                    signals.Add(_normalizer.CreateNumericSignal("perf_disk_queue_length", diskQueue, "count", "PerfCounter"));
                    
                    // High disk queue (>2) indicates bottleneck
                    signals.Add(_normalizer.CreateBooleanSignal("perf_disk_bottleneck", diskQueue > 2, "Calculated"));
                }
                catch
                {
                    signals.Add(_normalizer.CreateNumericSignal("perf_disk_queue_length", 0, "count", "PerfCounter", 0.0));
                }

                // Context switches per second (high values indicate CPU contention)
                try
                {
                    var contextCounter = new PerformanceCounter("System", "Context Switches/sec");
                    contextCounter.NextValue();
                    System.Threading.Thread.Sleep(100);
                    var contextSwitches = contextCounter.NextValue();
                    signals.Add(_normalizer.CreateNumericSignal("perf_context_switches", contextSwitches, "per_sec", "PerfCounter"));
                }
                catch
                {
                    signals.Add(_normalizer.CreateNumericSignal("perf_context_switches", 0, "per_sec", "PerfCounter", 0.0));
                }

                // Get process information for bottleneck analysis
                var processes = Process.GetProcesses();
                var totalCpuTime = processes.Sum(p => { try { return p.TotalProcessorTime.TotalMilliseconds; } catch { return 0; } });
                var totalMemory = processes.Sum(p => { try { return p.WorkingSet64; } catch { return 0L; } });

                signals.Add(_normalizer.CreateSignal("perf_process_count", processes.Length, "count", "Process"));
                signals.Add(_normalizer.CreateSizeSignal("perf_total_memory_used", totalMemory, "Process"));

                // Find top 5 CPU consumers
                var topCpuProcesses = processes
                    .Select(p => new { 
                        Name = p.ProcessName, 
                        CpuTime = GetSafeCpuTime(p),
                        Memory = GetSafeMemory(p)
                    })
                    .OrderByDescending(p => p.CpuTime)
                    .Take(5)
                    .ToList();

                for (int i = 0; i < topCpuProcesses.Count; i++)
                {
                    var proc = topCpuProcesses[i];
                    signals.Add(_normalizer.CreateSignal($"perf_top_cpu_{i + 1}_name", proc.Name, "string", "Process"));
                    signals.Add(_normalizer.CreateNumericSignal($"perf_top_cpu_{i + 1}_time", proc.CpuTime, "ms", "Process"));
                }

                // Find top 5 memory consumers
                var topMemProcesses = processes
                    .Select(p => new { 
                        Name = p.ProcessName, 
                        Memory = GetSafeMemory(p)
                    })
                    .OrderByDescending(p => p.Memory)
                    .Take(5)
                    .ToList();

                for (int i = 0; i < topMemProcesses.Count; i++)
                {
                    var proc = topMemProcesses[i];
                    signals.Add(_normalizer.CreateSignal($"perf_top_mem_{i + 1}_name", proc.Name, "string", "Process"));
                    signals.Add(_normalizer.CreateSizeSignal($"perf_top_mem_{i + 1}_size", proc.Memory, "Process"));
                }

                // Check for performance bottleneck indicators
                var cpuBottleneck = cpuUsage > 80;
                var memoryBottleneck = availableRam < 1024; // Less than 1GB available
                
                signals.Add(_normalizer.CreateBooleanSignal("perf_cpu_bottleneck", cpuBottleneck, "Calculated"));
                signals.Add(_normalizer.CreateBooleanSignal("perf_memory_bottleneck", memoryBottleneck, "Calculated"));

                // System responsiveness score (0-100, higher is better)
                var responsivenessScore = 100.0;
                if (cpuUsage > 80) responsivenessScore -= 30;
                if (availableRam < 1024) responsivenessScore -= 30;
                
                try
                {
                    var diskCounter = new PerformanceCounter("PhysicalDisk", "Avg. Disk Queue Length", "_Total");
                    diskCounter.NextValue();
                    System.Threading.Thread.Sleep(100);
                    if (diskCounter.NextValue() > 2) responsivenessScore -= 20;
                }
                catch { }

                signals.Add(_normalizer.CreateNumericSignal("perf_responsiveness_score", Math.Max(0, responsivenessScore), "score", "Calculated"));

                // Cleanup
                cpuCounter.Dispose();
                ramCounter.Dispose();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Performance collector error: {ex.Message}");
            }

            return signals;
        });
    }

    private static double GetSafeCpuTime(Process p)
    {
        try { return p.TotalProcessorTime.TotalMilliseconds; }
        catch { return 0; }
    }

    private static long GetSafeMemory(Process p)
    {
        try { return p.WorkingSet64; }
        catch { return 0; }
    }
}
