namespace DiagnosticPlatform.Core.Models;

public class DiagnosticReport
{
    public string ReportId { get; set; } = Guid.NewGuid().ToString();
    public DateTime GeneratedAt { get; set; } = DateTime.UtcNow;
    public string DeviceId { get; set; } = string.Empty;
    public string LicenseTier { get; set; } = "free";
    public SystemInfo SystemInfo { get; set; } = new();
    public List<Finding> Findings { get; set; } = new();
    public DiagnosticStatus Status { get; set; }
    public List<Signal> Signals { get; set; } = new();
    public string Disclaimer { get; set; } = "This diagnostic report is provided AS-IS for guidance only. No warranties or guarantees are made regarding accuracy. You are responsible for verifying all recommendations before taking action. See Terms of Service for full details.";
}

public class SystemInfo
{
    public string OsVersion { get; set; } = string.Empty;
    public string CpuModel { get; set; } = string.Empty;
    public string GpuModel { get; set; } = string.Empty;
    public long RamTotal { get; set; }
    public string BiosVersion { get; set; } = string.Empty;
    public string MotherboardModel { get; set; } = string.Empty;
    public List<string> StorageDevices { get; set; } = new();
}

public enum DiagnosticStatus
{
    Healthy,
    Warning,
    Critical,
    Unknown
}
