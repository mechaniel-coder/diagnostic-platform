using System.Management;
using System.Security.Cryptography;
using System.Text;

namespace DiagnosticPlatform.Core.Licensing;

public class HardwareId
{
    public static string Generate()
    {
        var components = new List<string>();

        try
        {
            // CPU ID
            components.Add(GetWmiValue("Win32_Processor", "ProcessorId"));
            
            // Motherboard serial
            components.Add(GetWmiValue("Win32_BaseBoard", "SerialNumber"));
            
            // BIOS serial
            components.Add(GetWmiValue("Win32_BIOS", "SerialNumber"));
        }
        catch
        {
            // Fallback to machine name if WMI fails
            components.Add(Environment.MachineName);
        }

        var combined = string.Join("|", components.Where(c => !string.IsNullOrWhiteSpace(c)));
        return ComputeSha256Hash(combined);
    }

    private static string GetWmiValue(string className, string propertyName)
    {
        try
        {
            using var searcher = new ManagementObjectSearcher($"SELECT {propertyName} FROM {className}");
            using var collection = searcher.Get();
            
            foreach (var obj in collection)
            {
                var value = obj[propertyName]?.ToString();
                if (!string.IsNullOrWhiteSpace(value))
                    return value.Trim();
            }
        }
        catch
        {
            // Silently fail - will use fallback
        }

        return string.Empty;
    }

    private static string ComputeSha256Hash(string rawData)
    {
        using var sha256 = SHA256.Create();
        var bytes = sha256.ComputeHash(Encoding.UTF8.GetBytes(rawData));
        return Convert.ToHexString(bytes).ToLower();
    }
}
