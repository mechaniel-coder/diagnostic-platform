using DiagnosticPlatform.Core.Models;
using System.Text.Json;

namespace DiagnosticPlatform.Core.Engine;

public class RuleEngine
{
    private readonly List<Rule> _rules = new();

    public void LoadRulesFromFile(string filePath)
    {
        var json = File.ReadAllText(filePath);
        
        // Try to deserialize as array first (core_instability format)
        try
        {
            var rules = JsonSerializer.Deserialize<List<Rule>>(json);
            if (rules != null)
            {
                _rules.AddRange(rules);
                return;
            }
        }
        catch
        {
            // Not an array, try as RulePack object
        }
        
        // Try to deserialize as RulePack object (thermal_advanced/hardware_health format)
        try
        {
            var rulePack = JsonSerializer.Deserialize<RulePack>(json);
            if (rulePack?.Rules != null)
            {
                _rules.AddRange(rulePack.Rules);
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Failed to parse rule file {filePath}: {ex.Message}");
        }
    }

    private class RulePack
    {
        [System.Text.Json.Serialization.JsonPropertyName("rules")]
        public List<Rule>? Rules { get; set; }
    }

    public void LoadRulesFromDirectory(string directoryPath)
    {
        if (!Directory.Exists(directoryPath))
            return;

        var jsonFiles = Directory.GetFiles(directoryPath, "*.json");
        
        foreach (var file in jsonFiles)
        {
            try
            {
                LoadRulesFromFile(file);
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Failed to load rule file {file}: {ex.Message}");
            }
        }
    }

    public void LoadRulePack(string packName, string rulesDirectory)
    {
        var packFile = Path.Combine(rulesDirectory, $"{packName}.json");
        if (File.Exists(packFile))
        {
            LoadRulesFromFile(packFile);
        }
    }

    public List<Finding> Evaluate(List<Signal> signals)
    {
        var findings = new List<Finding>();
        var signalLookup = signals.ToDictionary(s => s.Id, s => s);

        foreach (var rule in _rules)
        {
            if (EvaluateRule(rule, signalLookup))
            {
                var finding = new Finding
                {
                    RuleId = rule.RuleId,
                    Category = rule.Category,
                    Severity = rule.Severity,
                    Confidence = CalculateConfidence(rule, signalLookup),
                    Summary = rule.Explanation.Summary,
                    Technical = rule.Explanation.Technical,
                    UserFriendly = rule.Explanation.UserFriendly,
                    Recommendations = rule.Recommendations,
                    DetectedAt = DateTime.UtcNow
                };

                findings.Add(finding);
            }
        }

        return findings.OrderBy(f => GetPriorityGroup(f.Category))
                      .ThenByDescending(f => GetSeverityPriority(f.Severity))
                      .ThenByDescending(f => f.Confidence)
                      .ToList();
    }

    public static bool IsSystemRequiredCategory(string category)
    {
        if (string.IsNullOrWhiteSpace(category))
            return false;

        return category.ToLowerInvariant() switch
        {
            "hardware" => true,
            "storage" => true,
            "thermal" => true,
            "security" => true,
            "stability" => true,
            "network" => true,
            _ => false
        };
    }

    private int GetPriorityGroup(string category) => IsSystemRequiredCategory(category) ? 0 : 1;

    private int GetSeverityPriority(string severity) => severity.ToLower() switch
    {
        "critical" => 3,
        "high" => 2,
        "medium" => 1,
        _ => 0
    };

    private bool EvaluateRule(Rule rule, Dictionary<string, Signal> signals)
    {
        // Check exclusions first
        if (rule.Exclusions.Any(exclusion => signals.ContainsKey(exclusion)))
            return false;

        // Evaluate ALL conditions
        if (rule.Conditions.All.Any())
        {
            if (!rule.Conditions.All.All(c => EvaluateCondition(c, signals)))
                return false;
        }

        // Evaluate ANY conditions
        if (rule.Conditions.Any.Any())
        {
            if (!rule.Conditions.Any.Any(c => EvaluateCondition(c, signals)))
                return false;
        }

        // Evaluate NONE conditions
        if (rule.Conditions.None.Any())
        {
            if (rule.Conditions.None.Any(c => EvaluateCondition(c, signals)))
                return false;
        }

        return true;
    }

    private bool EvaluateCondition(Condition condition, Dictionary<string, Signal> signals)
    {
        if (!signals.TryGetValue(condition.Signal, out var signal))
            return false;

        return condition.Operator switch
        {
            "==" => CompareValues(signal.Value, condition.Value, (a, b) => Math.Abs(a - b) < 0.001),
            "!=" => CompareValues(signal.Value, condition.Value, (a, b) => Math.Abs(a - b) >= 0.001),
            ">" => CompareValues(signal.Value, condition.Value, (a, b) => a > b),
            ">=" => CompareValues(signal.Value, condition.Value, (a, b) => a >= b),
            "<" => CompareValues(signal.Value, condition.Value, (a, b) => a < b),
            "<=" => CompareValues(signal.Value, condition.Value, (a, b) => a <= b),
            "exists" => true,
            _ => false
        };
    }

    private bool CompareValues(object signalValue, object conditionValue, Func<double, double, bool> comparison)
    {
        try
        {
            if (signalValue is bool boolSignal && conditionValue is bool boolCondition)
            {
                return boolSignal == boolCondition;
            }

            // Handle JsonElement from deserialization
            if (conditionValue is System.Text.Json.JsonElement jsonElement)
            {
                conditionValue = jsonElement.ValueKind switch
                {
                    System.Text.Json.JsonValueKind.Number => jsonElement.GetDouble(),
                    System.Text.Json.JsonValueKind.String => jsonElement.GetString() ?? "",
                    System.Text.Json.JsonValueKind.True => true,
                    System.Text.Json.JsonValueKind.False => false,
                    _ => jsonElement.ToString()
                };
            }

            var a = Convert.ToDouble(signalValue);
            var b = Convert.ToDouble(conditionValue);
            return comparison(a, b);
        }
        catch
        {
            // Fallback to string comparison
            return signalValue.ToString() == conditionValue.ToString();
        }
    }

    private double CalculateConfidence(Rule rule, Dictionary<string, Signal> signals)
    {
        var relevantSignals = rule.Conditions.All
            .Concat(rule.Conditions.Any)
            .Concat(rule.Conditions.None)
            .Where(c => signals.ContainsKey(c.Signal))
            .Select(c => signals[c.Signal])
            .ToList();

        if (!relevantSignals.Any())
            return rule.ConfidenceWeight;

        var avgSignalConfidence = relevantSignals.Average(s => s.Confidence);
        var dataCompleteness = (double)relevantSignals.Count / 
            (rule.Conditions.All.Count + rule.Conditions.Any.Count + rule.Conditions.None.Count);
        
        return rule.ConfidenceWeight * avgSignalConfidence * Math.Max(dataCompleteness, 0.5);
    }
}
