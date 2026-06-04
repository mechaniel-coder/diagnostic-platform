using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public interface ILicenseService
{
    Task<LicenseEntity?> ValidateLicenseAsync(string hardwareId);
    Task<int> CreateLicenseAsync(string hardwareId, string tier, string[] rulePacks, DateTime? expiryDate);
}
