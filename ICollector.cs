using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.Collectors;

public interface ICollector
{
    string Name { get; }
    Task<CollectorResult> CollectAsync();
}
