using System.ComponentModel.DataAnnotations;

namespace DiagnosticPlatform.Server.Models;

public class LicenseEntity
{
    [Key]
    public int Id { get; set; }

    [Required]
    [MaxLength(256)]
    public string HardwareId { get; set; } = "";

    [Required]
    [MaxLength(50)]
    public string Tier { get; set; } = "free";

    public DateTime? ExpiryDate { get; set; }

    [Required]
    public string RulePacks { get; set; } = "[]";

    public bool IsActive { get; set; } = true;

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public DateTime? LastValidated { get; set; }
}
