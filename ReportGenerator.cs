using DiagnosticPlatform.Core.Models;
using System.Text.Json;

namespace DiagnosticPlatform.Core.Reports;

public class ReportGenerator
{
    public DiagnosticReport CreateReport(SystemInfo systemInfo, List<Signal> signals, List<Finding> findings, string licenseTier)
    {
        var status = DetermineStatus(findings);

        return new DiagnosticReport
        {
            ReportId = Guid.NewGuid().ToString(),
            GeneratedAt = DateTime.UtcNow,
            DeviceId = Licensing.HardwareId.Generate(),
            LicenseTier = licenseTier,
            SystemInfo = systemInfo,
            Signals = signals,
            Findings = findings,
            Status = status
        };
    }

    public string GenerateJsonReport(DiagnosticReport report)
    {
        var options = new JsonSerializerOptions
        {
            WriteIndented = true,
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase
        };

        return JsonSerializer.Serialize(report, options);
    }

    public string GenerateTextReport(DiagnosticReport report)
    {
        var sb = new System.Text.StringBuilder();

        sb.AppendLine("═══════════════════════════════════════════════════════════");
        sb.AppendLine("           DIAGNOSTIC REPORT");
        sb.AppendLine("═══════════════════════════════════════════════════════════");
        sb.AppendLine();
        sb.AppendLine($"Report ID:       {report.ReportId}");
        sb.AppendLine($"Generated:       {report.GeneratedAt:yyyy-MM-dd HH:mm:ss UTC}");
        sb.AppendLine($"License Tier:    {report.LicenseTier.ToUpper()}");
        sb.AppendLine($"Overall Status:  {GetStatusSymbol(report.Status)} {report.Status.ToString().ToUpper()}");
        sb.AppendLine();

        sb.AppendLine("───────────────────────────────────────────────────────────");
        sb.AppendLine("SYSTEM INFORMATION");
        sb.AppendLine("───────────────────────────────────────────────────────────");
        sb.AppendLine($"OS:              {report.SystemInfo.OsVersion}");
        sb.AppendLine($"CPU:             {report.SystemInfo.CpuModel}");
        sb.AppendLine($"GPU:             {report.SystemInfo.GpuModel}");
        sb.AppendLine($"RAM:             {report.SystemInfo.RamTotal / (1024 * 1024 * 1024)} GB");
        sb.AppendLine($"BIOS:            {report.SystemInfo.BiosVersion}");
        sb.AppendLine($"Motherboard:     {report.SystemInfo.MotherboardModel}");
        sb.AppendLine();

        if (report.Findings.Any())
        {
            sb.AppendLine("───────────────────────────────────────────────────────────");
            sb.AppendLine($"FINDINGS ({report.Findings.Count})");
            sb.AppendLine("───────────────────────────────────────────────────────────");
            sb.AppendLine();

            foreach (var finding in report.Findings)
            {
                sb.AppendLine($"[{finding.Severity.ToUpper()}] {finding.Summary}");
                sb.AppendLine($"  Confidence: {finding.Confidence:P0}");
                sb.AppendLine($"  Category:   {finding.Category}");
                sb.AppendLine();
                sb.AppendLine($"  What's happening:");
                sb.AppendLine($"  {finding.UserFriendly}");
                sb.AppendLine();
                sb.AppendLine($"  Technical details:");
                sb.AppendLine($"  {finding.Technical}");
                sb.AppendLine();
                sb.AppendLine($"  Recommendations:");
                foreach (var rec in finding.Recommendations)
                {
                    sb.AppendLine($"    • {rec}");
                }
                sb.AppendLine();
                sb.AppendLine("  ─────────────────────────────────────────────────────");
                sb.AppendLine();
            }
        }
        else
        {
            sb.AppendLine("───────────────────────────────────────────────────────────");
            sb.AppendLine("✓ NO ISSUES DETECTED");
            sb.AppendLine("───────────────────────────────────────────────────────────");
            sb.AppendLine();
            sb.AppendLine("Your system appears to be operating normally.");
            sb.AppendLine();
        }

        sb.AppendLine("═══════════════════════════════════════════════════════════");
        sb.AppendLine("DISCLAIMER");
        sb.AppendLine("═══════════════════════════════════════════════════════════");
        sb.AppendLine(report.Disclaimer);
        sb.AppendLine();

        return sb.ToString();
    }

    public void SaveReports(DiagnosticReport report, string outputDirectory)
    {
        Directory.CreateDirectory(outputDirectory);

        var timestamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
        var jsonPath = Path.Combine(outputDirectory, $"diagnostic_report_{timestamp}.json");
        var textPath = Path.Combine(outputDirectory, $"diagnostic_report_{timestamp}.txt");

        File.WriteAllText(jsonPath, GenerateJsonReport(report));
        File.WriteAllText(textPath, GenerateTextReport(report));

        Console.WriteLine($"Reports saved to:");
        Console.WriteLine($"  JSON: {jsonPath}");
        Console.WriteLine($"  TEXT: {textPath}");
    }

    private DiagnosticStatus DetermineStatus(List<Finding> findings)
    {
        if (!findings.Any())
            return DiagnosticStatus.Healthy;

        if (findings.Any(f => f.Severity.ToLower() == "critical"))
            return DiagnosticStatus.Critical;

        if (findings.Any(f => f.Severity.ToLower() == "high"))
            return DiagnosticStatus.Warning;

        return DiagnosticStatus.Warning;
    }

    private string GetStatusSymbol(DiagnosticStatus status) => status switch
    {
        DiagnosticStatus.Healthy => "✓",
        DiagnosticStatus.Warning => "⚠",
        DiagnosticStatus.Critical => "✗",
        _ => "?"
    };
}
