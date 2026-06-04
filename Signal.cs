namespace DiagnosticPlatform.Core.Models;

public class Signal
{
    public string Id { get; set; } = string.Empty;
    public object Value { get; set; } = null!;
    public string Unit { get; set; } = string.Empty;
    public DateTime Timestamp { get; set; }
    public string Source { get; set; } = string.Empty;
    public double Confidence { get; set; } = 1.0;

    public T GetValue<T>()
    {
        if (Value is T typedValue)
            return typedValue;
        
        return (T)Convert.ChangeType(Value, typeof(T));
    }
}
