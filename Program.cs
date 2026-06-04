using DiagnosticPlatform.Core.Licensing;
using DiagnosticPlatform.Core.Models;
using System.Text.Json;

namespace LicenseGenerator;

class Program
{
    static void Main(string[] args)
    {
        Console.WriteLine("╔═══════════════════════════════════════════════════════════╗");
        Console.WriteLine("║          DIAGNOSTIC PLATFORM - LICENSE GENERATOR          ║");
        Console.WriteLine("╚═══════════════════════════════════════════════════════════╝");
        Console.WriteLine();

        // Get hardware ID
        var hardwareId = HardwareId.Generate();
        Console.WriteLine($"Hardware ID: {hardwareId}");
        Console.WriteLine();

        // Create Offline license with all rule packs
        var license = new License
        {
            LicenseKey = "OFFLINE-DEV-" + Guid.NewGuid().ToString()[..8].ToUpper(),
            HardwareId = hardwareId,
            Tier = LicenseTier.Offline,
            RulePacks = new List<string>
            {
                "core_instability",
                "thermal_advanced",
                "performance_bottleneck",
                "hardware_health"
            },
            Expiry = DateTime.UtcNow.AddYears(10), // Valid for 10 years
            IssuedAt = DateTime.UtcNow,
            Signature = "DEV_SIGNATURE_" + Guid.NewGuid().ToString()
        };

        Console.WriteLine($"License Key: {license.LicenseKey}");
        Console.WriteLine($"Tier: {license.Tier}");
        Console.WriteLine($"Expiry: {license.Expiry:yyyy-MM-dd}");
        Console.WriteLine($"Rule Packs: {string.Join(", ", license.RulePacks)}");
        Console.WriteLine();

        // Save to multiple locations
        var locations = new[]
        {
            Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "license.json"),
            Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "..", "..", "..", "..", "..", "Clients", "DiagnosticPlatform.Client.Paid", "bin", "Debug", "net8.0", "license.json"),
            Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "..", "..", "..", "..", "..", "Clients", "DiagnosticPlatform.Client.Offline", "bin", "Debug", "net8.0", "license.json")
        };

        var json = JsonSerializer.Serialize(license, new JsonSerializerOptions { WriteIndented = true });
        
        Console.WriteLine("Saving license files...");
        foreach (var location in locations)
        {
            try
            {
                var dir = Path.GetDirectoryName(location);
                if (!string.IsNullOrEmpty(dir))
                {
                    Directory.CreateDirectory(dir);
                    File.WriteAllText(location, json);
                    Console.WriteLine($"✓ {Path.GetFileName(Path.GetDirectoryName(location))}/{Path.GetFileName(location)}");
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"✗ Failed: {ex.Message}");
            }
        }

        Console.WriteLine();
        Console.WriteLine("License generation complete!");
        Console.WriteLine();
        Console.WriteLine("License JSON:");
        Console.WriteLine(json);
    }
}
