using System.Text.Json.Serialization;

namespace DiagnosticPlatform.Core.Models;

public class Rule
{
    [JsonPropertyName("rule_id")]
    public string RuleId { get; set; } = string.Empty;

    [JsonPropertyName("category")]
    public string Category { get; set; } = string.Empty;

    [JsonPropertyName("severity")]
    public string Severity { get; set; } = string.Empty;

    [JsonPropertyName("conditions")]
    public RuleConditions Conditions { get; set; } = new();

    [JsonPropertyName("confidence_weight")]
    public double ConfidenceWeight { get; set; }

    [JsonPropertyName("explanation")]
    public RuleExplanation Explanation { get; set; } = new();

    [JsonPropertyName("recommendations")]
    public List<string> Recommendations { get; set; } = new();

    [JsonPropertyName("exclusions")]
    public List<string> Exclusions { get; set; } = new();
}

public class RuleConditions
{
    [JsonPropertyName("all")]
    public List<Condition> All { get; set; } = new();

    [JsonPropertyName("any")]
    public List<Condition> Any { get; set; } = new();

    [JsonPropertyName("none")]
    public List<Condition> None { get; set; } = new();
}

public class Condition
{
    [JsonPropertyName("signal")]
    public string Signal { get; set; } = string.Empty;

    [JsonPropertyName("op")]
    public string Operator { get; set; } = string.Empty;

    [JsonPropertyName("value")]
    public object Value { get; set; } = null!;
}

public class RuleExplanation
{
    [JsonPropertyName("summary")]
    public string Summary { get; set; } = string.Empty;

    [JsonPropertyName("technical")]
    public string Technical { get; set; } = string.Empty;

    [JsonPropertyName("user_friendly")]
    public string UserFriendly { get; set; } = string.Empty;
}
