using Microsoft.EntityFrameworkCore;
using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Data;

public class DiagnosticDbContext : DbContext
{
    public DiagnosticDbContext(DbContextOptions<DiagnosticDbContext> options) : base(options)
    {
    }

    public DbSet<DiagnosticReportEntity> Reports { get; set; }
    public DbSet<LicenseEntity> Licenses { get; set; }
    public DbSet<RulePackEntity> RulePacks { get; set; }
    public DbSet<TechnicianEntity> Technicians { get; set; }
    public DbSet<TechnicianResponseEntity> TechnicianResponses { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Configure indexes
        modelBuilder.Entity<DiagnosticReportEntity>()
            .HasIndex(r => r.HardwareId);

        modelBuilder.Entity<DiagnosticReportEntity>()
            .HasIndex(r => r.Status);

        modelBuilder.Entity<DiagnosticReportEntity>()
            .HasIndex(r => r.CreatedAt);

        modelBuilder.Entity<LicenseEntity>()
            .HasIndex(l => l.HardwareId)
            .IsUnique();

        modelBuilder.Entity<LicenseEntity>()
            .HasIndex(l => l.Tier);

        // Seed data
        modelBuilder.Entity<RulePackEntity>().HasData(
            new RulePackEntity { Id = 1, Name = "core_instability", Tier = "free", IsActive = true },
            new RulePackEntity { Id = 2, Name = "thermal_advanced", Tier = "paid", IsActive = true },
            new RulePackEntity { Id = 3, Name = "performance_bottleneck", Tier = "paid", IsActive = true }
        );
    }
}
