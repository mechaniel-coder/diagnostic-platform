using Microsoft.AspNetCore.Mvc;
using DiagnosticPlatform.Server.Services;
using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.Server.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ReportsController : ControllerBase
{
    private readonly IReportService _reportService;
    private readonly ILogger<ReportsController> _logger;

    public ReportsController(IReportService reportService, ILogger<ReportsController> logger)
    {
        _reportService = reportService;
        _logger = logger;
    }

    [HttpPost("submit")]
    public async Task<IActionResult> SubmitReport([FromBody] DiagnosticReport report)
    {
        try
        {
            var reportId = await _reportService.SubmitReportAsync(report);
            _logger.LogInformation("Report submitted: {ReportId}", reportId);

            return Ok(new
            {
                success = true,
                reportId = reportId,
                message = "Report submitted successfully"
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error submitting report");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpGet("{reportId}")]
    public async Task<IActionResult> GetReport(Guid reportId)
    {
        try
        {
            var report = await _reportService.GetReportAsync(reportId);
            if (report == null)
                return NotFound(new { success = false, error = "Report not found" });

            return Ok(new { success = true, report });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving report");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpGet("pending")]
    public async Task<IActionResult> GetPendingReports()
    {
        try
        {
            var reports = await _reportService.GetPendingReportsAsync();
            return Ok(new { success = true, reports, count = reports.Count });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving pending reports");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpPost("{reportId}/assign")]
    public async Task<IActionResult> AssignTechnician(Guid reportId, [FromBody] AssignTechnicianRequest request)
    {
        try
        {
            await _reportService.AssignTechnicianAsync(reportId, request.TechnicianId);
            return Ok(new { success = true, message = "Technician assigned successfully" });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error assigning technician");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpPost("{reportId}/autofix")]
    public async Task<IActionResult> SubmitAutoFixResults(Guid reportId, [FromBody] AutoFixSubmission submission)
    {
        try
        {
            await _reportService.SubmitAutoFixResultsAsync(reportId, submission);
            _logger.LogInformation("Auto-fix results submitted for report: {ReportId}", reportId);
            return Ok(new { success = true, message = "Auto-fix results submitted successfully" });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error submitting auto-fix results");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpGet("autofix/stats")]
    public async Task<IActionResult> GetAutoFixStatistics([FromQuery] int days = 30)
    {
        try
        {
            var stats = await _reportService.GetAutoFixStatisticsAsync(days);
            return Ok(new { success = true, stats });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving auto-fix statistics");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }
}

public class AssignTechnicianRequest
{
    public int TechnicianId { get; set; }
}

public class AutoFixSubmission
{
    public string Mode { get; set; } = "safe";
    public string ResultsJson { get; set; } = "";
    public int ActionsTotal { get; set; }
    public int ActionsSucceeded { get; set; }
}
