using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.Collectors;

public class CollectorResult
{
    public bool Success { get; set; }
    public string CollectorName { get; set; } = string.Empty;
    public List<Signal> Signals { get; set; } = new();
    public string? ErrorMessage { get; set; }
    public TimeSpan ExecutionTime { get; set; }
}
