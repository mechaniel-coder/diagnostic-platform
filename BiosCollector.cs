using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Bios;

public class BiosCollector : CollectorBase
{
    public override string Name => "BIOS";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get BIOS information
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_BIOS"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        // BIOS Version
                        var version = obj["Version"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("bios_version", version, "string", "WMI"));

                        // BIOS Manufacturer
                        var manufacturer = obj["Manufacturer"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("bios_manufacturer", manufacturer, "string", "WMI"));

                        // BIOS Release Date
                        var releaseDate = obj["ReleaseDate"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("bios_release_date", releaseDate, "string", "WMI"));

                        // Serial Number
                        var serialNumber = obj["SerialNumber"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("bios_serial_number", serialNumber, "string", "WMI"));

                        // SMBIOS Version
                        var smbiosVersion = $"{obj["SMBIOSMajorVersion"]}.{obj["SMBIOSMinorVersion"]}";
                        signals.Add(_normalizer.CreateSignal("bios_smbios_version", smbiosVersion, "string", "WMI"));
                    }
                }

                // Get Motherboard information
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_BaseBoard"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        // Motherboard Manufacturer
                        var manufacturer = obj["Manufacturer"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("motherboard_manufacturer", manufacturer, "string", "WMI"));

                        // Motherboard Model
                        var product = obj["Product"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("motherboard_model", product, "string", "WMI"));

                        // Motherboard Serial Number
                        var serialNumber = obj["SerialNumber"]?.ToString() ?? "Unknown";
                        signals.Add(_normalizer.CreateSignal("motherboard_serial_number", serialNumber, "string", "WMI"));
                    }
                }

                // Get Boot Configuration
                using (var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_BootConfiguration"))
                {
                    foreach (var obj in searcher.Get().Cast<ManagementObject>())
                    {
                        var bootDirectory = obj["BootDirectory"]?.ToString() ?? "";
                        signals.Add(_normalizer.CreateSignal("boot_directory", bootDirectory, "string", "WMI"));
                    }
                }

                // Check for UEFI vs Legacy BIOS
                var isUefi = Directory.Exists(@"C:\Windows\Panther\EFI");
                signals.Add(_normalizer.CreateBooleanSignal("boot_mode_uefi", isUefi, "FileSystem"));

                // Check Secure Boot status (requires elevated privileges)
                try
                {
                    using var searcher = new ManagementObjectSearcher(@"root\cimv2\Security\MicrosoftVolumeEncryption", 
                        "SELECT * FROM Win32_EncryptableVolume");
                    var hasSecureBoot = searcher.Get().Count > 0;
                    signals.Add(_normalizer.CreateBooleanSignal("secure_boot_enabled", hasSecureBoot, "WMI", 0.6));
                }
                catch
                {
                    signals.Add(_normalizer.CreateBooleanSignal("secure_boot_enabled", false, "WMI", 0.0));
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"BIOS collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
