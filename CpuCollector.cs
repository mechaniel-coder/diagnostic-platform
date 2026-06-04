using System.Management;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.Hardware;

public class CpuCollector : CollectorBase
{
    public override string Name => "CPU";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();

            try
            {
                // Get CPU information
                using var searcher = new ManagementObjectSearcher("SELECT * FROM Win32_Processor");
                foreach (var obj in searcher.Get().Cast<ManagementObject>())
                {
                    // CPU Model
                    var cpuName = obj["Name"]?.ToString() ?? "Unknown";
                    signals.Add(_normalizer.CreateSignal("cpu_model", cpuName, "string", "WMI"));

                    // Current Clock Speed (MHz)
                    var currentSpeed = Convert.ToDouble(obj["CurrentClockSpeed"] ?? 0);
                    signals.Add(_normalizer.CreateFrequencySignal("cpu_frequency_current", currentSpeed, "WMI"));

                    // Max Clock Speed (MHz)
                    var maxSpeed = Convert.ToDouble(obj["MaxClockSpeed"] ?? 0);
                    signals.Add(_normalizer.CreateFrequencySignal("cpu_frequency_max", maxSpeed, "WMI"));

                    // Load Percentage
                    var loadPercentage = Convert.ToDouble(obj["LoadPercentage"] ?? 0);
                    signals.Add(_normalizer.CreatePercentageSignal("cpu_load", loadPercentage, "WMI"));

                    // Number of Cores
                    var cores = Convert.ToInt32(obj["NumberOfCores"] ?? 0);
                    signals.Add(_normalizer.CreateSignal("cpu_cores", cores, "count", "WMI"));

                    // Number of Logical Processors
                    var logicalProcessors = Convert.ToInt32(obj["NumberOfLogicalProcessors"] ?? 0);
                    signals.Add(_normalizer.CreateSignal("cpu_logical_processors", logicalProcessors, "count", "WMI"));

                    // Voltage
                    if (obj["CurrentVoltage"] != null)
                    {
                        var voltage = Convert.ToDouble(obj["CurrentVoltage"]) / 10.0;
                        signals.Add(_normalizer.CreateNumericSignal("cpu_voltage", voltage, "V", "WMI"));
                    }
                }

                // Get CPU temperature (if available via WMI)
                try
                {
                    using var tempSearcher = new ManagementObjectSearcher(@"root\WMI", "SELECT * FROM MSAcpi_ThermalZoneTemperature");
                    foreach (var obj in tempSearcher.Get().Cast<ManagementObject>())
                    {
                        var temp = Convert.ToDouble(obj["CurrentTemperature"]);
                        var celsius = (temp / 10.0) - 273.15; // Convert from decikelvin to Celsius
                        signals.Add(_normalizer.CreateTemperatureSignal("cpu_temp_max", celsius, "WMI", 0.7));
                    }
                }
                catch
                {
                    // Temperature might not be available via WMI on all systems
                    signals.Add(_normalizer.CreateTemperatureSignal("cpu_temp_max", 0, "WMI", 0.0));
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"CPU collector error: {ex.Message}");
            }

            return signals;
        });
    }
}
