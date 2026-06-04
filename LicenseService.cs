using Microsoft.EntityFrameworkCore;
using System.Text.Json;
using DiagnosticPlatform.Server.Data;
using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public class LicenseService : ILicenseService
{
    private readonly DiagnosticDbContext _context;

    public LicenseService(DiagnosticDbContext context)
    {
        _context = context;
    }

    public async Task<LicenseEntity?> ValidateLicenseAsync(string hardwareId)
    {
        var license = await _context.Licenses
            .FirstOrDefaultAsync(l => l.HardwareId == hardwareId && l.IsActive);

        if (license == null)
            return null;

        // Check expiry
        if (license.ExpiryDate.HasValue && license.ExpiryDate.Value < DateTime.UtcNow)
        {
            license.IsActive = false;
            await _context.SaveChangesAsync();
            return null;
        }

        // Update last validated
        license.LastValidated = DateTime.UtcNow;
        await _context.SaveChangesAsync();

        return license;
    }

    public async Task<int> CreateLicenseAsync(string hardwareId, string tier, string[] rulePacks, DateTime? expiryDate)
    {
        var license = new LicenseEntity
        {
            HardwareId = hardwareId,
            Tier = tier,
            RulePacks = JsonSerializer.Serialize(rulePacks),
            ExpiryDate = expiryDate,
            IsActive = true
        };

        _context.Licenses.Add(license);
        await _context.SaveChangesAsync();

        return license.Id;
    }
}
