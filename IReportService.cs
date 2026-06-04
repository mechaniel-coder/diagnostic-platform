using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Server.Controllers;

namespace DiagnosticPlatform.Server.Services;

public interface IReportService
{
    Task<Guid> SubmitReportAsync(DiagnosticReport report);
    Task<DiagnosticReport?> GetReportAsync(Guid reportId);
    Task<List<DiagnosticReport>> GetPendingReportsAsync();
    Task AssignTechnicianAsync(Guid reportId, int technicianId);
    Task SubmitAutoFixResultsAsync(Guid reportId, AutoFixSubmission submission);
    Task<AutoFixStatistics> GetAutoFixStatisticsAsync(int days);
}

public class AutoFixStatistics
{
    public int TotalReportsWithAutoFix { get; set; }
    public int TotalActionsAttempted { get; set; }
    public int TotalActionsSucceeded { get; set; }
    public double SuccessRate { get; set; }
    public Dictionary<string, int> ModeDistribution { get; set; } = new();
    public List<string> MostCommonActions { get; set; } = new();
}
