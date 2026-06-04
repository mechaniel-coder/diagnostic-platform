using System.Text.Json.Serialization;

namespace DiagnosticPlatform.Core.Models;

public class License
{
    [JsonPropertyName("license_key")]
    public string LicenseKey { get; set; } = string.Empty;

    [JsonPropertyName("hardware_id")]
    public string HardwareId { get; set; } = string.Empty;

    [JsonPropertyName("tier")]
    public LicenseTier Tier { get; set; } = LicenseTier.Free;

    [JsonPropertyName("rule_packs")]
    public List<string> RulePacks { get; set; } = new();

    [JsonPropertyName("expiry")]
    public DateTime? Expiry { get; set; }

    [JsonPropertyName("signature")]
    public string Signature { get; set; } = string.Empty;

    [JsonPropertyName("issued_at")]
    public DateTime IssuedAt { get; set; }

    [JsonPropertyName("last_validated")]
    public DateTime? LastValidated { get; set; }
}

public enum LicenseTier
{
    Free,
    Paid,
    Offline,
    Enterprise
}
