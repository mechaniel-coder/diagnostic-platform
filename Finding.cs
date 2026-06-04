namespace DiagnosticPlatform.Core.Models;

public class Finding
{
    public string RuleId { get; set; } = string.Empty;
    public string Category { get; set; } = string.Empty;
    public string Severity { get; set; } = string.Empty;
    public double Confidence { get; set; }
    public string Summary { get; set; } = string.Empty;
    public string Technical { get; set; } = string.Empty;
    public string UserFriendly { get; set; } = string.Empty;
    public List<string> Recommendations { get; set; } = new();
    public DateTime DetectedAt { get; set; }
}
