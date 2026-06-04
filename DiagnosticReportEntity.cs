using System.ComponentModel.DataAnnotations;

namespace DiagnosticPlatform.Server.Models;

public class DiagnosticReportEntity
{
    [Key]
    public int Id { get; set; }

    [Required]
    public Guid ReportId { get; set; }

    [Required]
    [MaxLength(256)]
    public string HardwareId { get; set; } = "";

    [Required]
    [MaxLength(50)]
    public string Tier { get; set; } = "";

    [Required]
    public string ReportJson { get; set; } = "";

    [MaxLength(50)]
    public string Status { get; set; } = "pending";

    public int? AssignedTechnicianId { get; set; }
    public TechnicianEntity? AssignedTechnician { get; set; }

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime? AssignedAt { get; set; }
    public DateTime? ResolvedAt { get; set; }

    // Auto-fix tracking
    public bool AutoFixAttempted { get; set; }
    public string? AutoFixMode { get; set; }
    public string? AutoFixResults { get; set; } // JSON of AutoFixResult[]
    public int AutoFixActionsTotal { get; set; }
    public int AutoFixActionsSucceeded { get; set; }
    public DateTime? AutoFixExecutedAt { get; set; }

    public ICollection<TechnicianResponseEntity> Responses { get; set; } = new List<TechnicianResponseEntity>();
}
