using System.Diagnostics;

namespace DiagnosticPlatform.Collectors;

public abstract class CollectorBase : ICollector
{
    public abstract string Name { get; }

    public async Task<CollectorResult> CollectAsync()
    {
        var sw = Stopwatch.StartNew();
        var result = new CollectorResult
        {
            CollectorName = Name
        };

        try
        {
            result.Signals = await CollectSignalsAsync();
            result.Success = true;
        }
        catch (Exception ex)
        {
            result.Success = false;
            result.ErrorMessage = $"{ex.GetType().Name}: {ex.Message}";
            Console.WriteLine($"[{Name}] Collection failed: {ex.Message}");
        }
        finally
        {
            sw.Stop();
            result.ExecutionTime = sw.Elapsed;
        }

        return result;
    }

    protected abstract Task<List<Core.Models.Signal>> CollectSignalsAsync();
}
