using System.ComponentModel.DataAnnotations;

namespace DiagnosticPlatform.Server.Models;

public class TechnicianResponseEntity
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int ReportId { get; set; }
    public DiagnosticReportEntity Report { get; set; } = null!;

    [Required]
    public int TechnicianId { get; set; }
    public TechnicianEntity Technician { get; set; } = null!;

    [Required]
    public string Summary { get; set; } = "";

    [Required]
    public string Priority { get; set; } = "medium";

    [Required]
    public string RecommendationsJson { get; set; } = "[]";

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
}
