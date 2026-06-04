using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.Core.Engine;

public class SignalNormalizer
{
    public Signal CreateSignal(string id, object value, string unit, string source, double confidence = 1.0)
    {
        return new Signal
        {
            Id = id,
            Value = value,
            Unit = unit,
            Timestamp = DateTime.UtcNow,
            Source = source,
            Confidence = confidence
        };
    }

    public Signal CreateBooleanSignal(string id, bool value, string source, double confidence = 1.0)
    {
        return CreateSignal(id, value, "boolean", source, confidence);
    }

    public Signal CreateNumericSignal(string id, double value, string unit, string source, double confidence = 1.0)
    {
        return CreateSignal(id, value, unit, source, confidence);
    }

    public Signal CreateTemperatureSignal(string id, double celsius, string source, double confidence = 1.0)
    {
        return CreateNumericSignal(id, celsius, "C", source, confidence);
    }

    public Signal CreatePercentageSignal(string id, double percentage, string source, double confidence = 1.0)
    {
        return CreateNumericSignal(id, percentage, "%", source, confidence);
    }

    public Signal CreateFrequencySignal(string id, double mhz, string source, double confidence = 1.0)
    {
        return CreateNumericSignal(id, mhz, "MHz", source, confidence);
    }

    public Signal CreateSizeSignal(string id, long bytes, string source, double confidence = 1.0)
    {
        return CreateNumericSignal(id, bytes, "bytes", source, confidence);
    }
}
