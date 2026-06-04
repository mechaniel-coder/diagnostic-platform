using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Hardware;

public class HardwareCollectorOrchestrator
{
    private readonly List<ICollector> _collectors = new();

    public HardwareCollectorOrchestrator()
    {
        _collectors.Add(new CpuCollector());
        _collectors.Add(new RamCollector());
        _collectors.Add(new StorageCollector());
    }

    public async Task<List<Signal>> CollectAllAsync()
    {
        var allSignals = new List<Signal>();
        var tasks = _collectors.Select(c => c.CollectAsync());
        var results = await Task.WhenAll(tasks);

        foreach (var result in results)
        {
            if (result.Success)
            {
                allSignals.AddRange(result.Signals);
                Console.WriteLine($"[{result.CollectorName}] Collected {result.Signals.Count} signals in {result.ExecutionTime.TotalMilliseconds:F0}ms");
            }
            else
            {
                Console.WriteLine($"[{result.CollectorName}] Failed: {result.ErrorMessage}");
            }
        }

        return allSignals;
    }

    public SystemInfo ExtractSystemInfo(List<Signal> signals)
    {
        var gpuModel = signals.FirstOrDefault(s => s.Id == "gpu_primary_name")?.Value.ToString();
        if (string.IsNullOrWhiteSpace(gpuModel))
            gpuModel = signals.FirstOrDefault(s => s.Id == "gpu_0_name")?.Value.ToString();

        return new SystemInfo
        {
            CpuModel = signals.FirstOrDefault(s => s.Id == "cpu_model")?.Value.ToString() ?? "Unknown",
            GpuModel = string.IsNullOrWhiteSpace(gpuModel) ? "Unknown" : gpuModel,
            RamTotal = signals.FirstOrDefault(s => s.Id == "ram_total")?.GetValue<long>() ?? 0,
            BiosVersion = "Unknown", // BIOS collector not yet implemented
            MotherboardModel = "Unknown",
            OsVersion = Environment.OSVersion.ToString(),
            StorageDevices = signals.Where(s => s.Id.Contains("_model")).Select(s => s.Value.ToString() ?? "").ToList()
        };
    }
}
