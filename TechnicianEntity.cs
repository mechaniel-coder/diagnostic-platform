using System.ComponentModel.DataAnnotations;

namespace DiagnosticPlatform.Server.Models;

public class TechnicianEntity
{
    [Key]
    public int Id { get; set; }

    [Required]
    [MaxLength(100)]
    public string Name { get; set; } = "";

    [MaxLength(200)]
    public string? Email { get; set; }

    [MaxLength(100)]
    public string? DiscordId { get; set; }

    public bool IsActive { get; set; } = true;

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public ICollection<DiagnosticReportEntity> AssignedReports { get; set; } = new List<DiagnosticReportEntity>();
    public ICollection<TechnicianResponseEntity> Responses { get; set; } = new List<TechnicianResponseEntity>();
}
