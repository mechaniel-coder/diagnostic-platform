using DiagnosticPlatform.Core.Models;
using System.Text.Json;

namespace DiagnosticPlatform.Core.Licensing;

public class LicenseValidator
{
    private readonly string _licensePath;

    public LicenseValidator(string licensePath = "license.json")
    {
        _licensePath = licensePath;
    }

    public (bool IsValid, License? License, string Message) ValidateLicense()
    {
        if (!File.Exists(_licensePath))
        {
            return (true, CreateFreeLicense(), "Free tier - no license file required");
        }

        try
        {
            var json = File.ReadAllText(_licensePath);
            var license = JsonSerializer.Deserialize<License>(json);

            if (license == null)
            {
                return (false, null, "Invalid license file format");
            }

            // Check hardware ID
            var currentHardwareId = HardwareId.Generate();
            if (license.HardwareId != currentHardwareId && license.Tier != LicenseTier.Free)
            {
                return (false, null, "License is not valid for this hardware");
            }

            // Check expiry
            if (license.Expiry.HasValue && license.Expiry.Value < DateTime.UtcNow)
            {
                return (false, null, $"License expired on {license.Expiry.Value:yyyy-MM-dd}");
            }

            // Update last validated time
            license.LastValidated = DateTime.UtcNow;
            SaveLicense(license);

            return (true, license, $"Valid {license.Tier} license");
        }
        catch (Exception ex)
        {
            return (false, null, $"License validation error: {ex.Message}");
        }
    }

    public static License CreateFreeLicense()
    {
        return new License
        {
            LicenseKey = "FREE",
            HardwareId = HardwareId.Generate(),
            Tier = LicenseTier.Free,
            RulePacks = new List<string> { "core_instability" },
            IssuedAt = DateTime.UtcNow
        };
    }

    public static License CreatePaidLicense(string licenseKey, List<string> rulePacks, DateTime? expiry = null)
    {
        return new License
        {
            LicenseKey = licenseKey,
            HardwareId = HardwareId.Generate(),
            Tier = LicenseTier.Paid,
            RulePacks = rulePacks,
            Expiry = expiry,
            IssuedAt = DateTime.UtcNow
        };
    }

    public void SaveLicense(License license)
    {
        var json = JsonSerializer.Serialize(license, new JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(_licensePath, json);
    }

    public List<string> GetAuthorizedRulePacks()
    {
        var (isValid, license, _) = ValidateLicense();
        return isValid && license != null ? license.RulePacks : new List<string> { "core_instability" };
    }
}
