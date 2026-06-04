using Microsoft.EntityFrameworkCore;
using System.Text.Json;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Server.Data;
using DiagnosticPlatform.Server.Models;
using DiagnosticPlatform.Server.Controllers;

namespace DiagnosticPlatform.Server.Services;

public class ReportService : IReportService
{
    private readonly DiagnosticDbContext _context;

    public ReportService(DiagnosticDbContext context)
    {
        _context = context;
    }

    public async Task<Guid> SubmitReportAsync(DiagnosticReport report)
    {
        // Parse ReportId (it's a string in the report model)
        var reportGuid = Guid.Parse(report.ReportId);
        
        // Generate hardware ID for tracking (in production, client should send this)
        var ramGB = report.SystemInfo.RamTotal / (1024 * 1024 * 1024);
        var hardwareId = $"{report.SystemInfo.CpuModel}_{ramGB}GB";
        
        var entity = new DiagnosticReportEntity
        {
            ReportId = reportGuid,
            HardwareId = hardwareId,
            Tier = report.LicenseTier,
            ReportJson = JsonSerializer.Serialize(report),
            Status = report.Findings.Any(f => f.Severity.ToLower() == "critical") ? "urgent" : "pending",
            CreatedAt = report.GeneratedAt
        };

        _context.Reports.Add(entity);
        await _context.SaveChangesAsync();

        return reportGuid;
    }

    public async Task<DiagnosticReport?> GetReportAsync(Guid reportId)
    {
        var entity = await _context.Reports
            .FirstOrDefaultAsync(r => r.ReportId == reportId);

        if (entity == null)
            return null;

        return JsonSerializer.Deserialize<DiagnosticReport>(entity.ReportJson);
    }

    public async Task<List<DiagnosticReport>> GetPendingReportsAsync()
    {
        var entities = await _context.Reports
            .Where(r => r.Status == "pending" || r.Status == "urgent")
            .OrderByDescending(r => r.Status == "urgent")
            .ThenBy(r => r.CreatedAt)
            .Take(50)
            .ToListAsync();

        return entities
            .Select(e => JsonSerializer.Deserialize<DiagnosticReport>(e.ReportJson))
            .Where(r => r != null)
            .Cast<DiagnosticReport>()
            .ToList();
    }

    public async Task AssignTechnicianAsync(Guid reportId, int technicianId)
    {
        var report = await _context.Reports
            .FirstOrDefaultAsync(r => r.ReportId == reportId);

        if (report == null)
            throw new Exception("Report not found");

        report.AssignedTechnicianId = technicianId;
        report.AssignedAt = DateTime.UtcNow;
        report.Status = "assigned";

        await _context.SaveChangesAsync();
    }

    public async Task SubmitAutoFixResultsAsync(Guid reportId, AutoFixSubmission submission)
    {
        var report = await _context.Reports
            .FirstOrDefaultAsync(r => r.ReportId == reportId);

        if (report == null)
            throw new Exception("Report not found");

        report.AutoFixAttempted = true;
        report.AutoFixMode = submission.Mode;
        report.AutoFixResults = submission.ResultsJson;
        report.AutoFixActionsTotal = submission.ActionsTotal;
        report.AutoFixActionsSucceeded = submission.ActionsSucceeded;
        report.AutoFixExecutedAt = DateTime.UtcNow;

        await _context.SaveChangesAsync();
    }

    public async Task<AutoFixStatistics> GetAutoFixStatisticsAsync(int days)
    {
        var cutoffDate = DateTime.UtcNow.AddDays(-days);
        
        var reportsWithAutoFix = await _context.Reports
            .Where(r => r.AutoFixAttempted && r.CreatedAt >= cutoffDate)
            .ToListAsync();

        var stats = new AutoFixStatistics
        {
            TotalReportsWithAutoFix = reportsWithAutoFix.Count,
            TotalActionsAttempted = reportsWithAutoFix.Sum(r => r.AutoFixActionsTotal),
            TotalActionsSucceeded = reportsWithAutoFix.Sum(r => r.AutoFixActionsSucceeded)
        };

        if (stats.TotalActionsAttempted > 0)
        {
            stats.SuccessRate = (double)stats.TotalActionsSucceeded / stats.TotalActionsAttempted * 100;
        }

        // Mode distribution
        stats.ModeDistribution = reportsWithAutoFix
            .GroupBy(r => r.AutoFixMode ?? "unknown")
            .ToDictionary(g => g.Key, g => g.Count());

        return stats;
    }
}
