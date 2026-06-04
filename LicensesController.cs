using Microsoft.AspNetCore.Mvc;
using DiagnosticPlatform.Server.Services;

namespace DiagnosticPlatform.Server.Controllers;

[ApiController]
[Route("api/[controller]")]
public class LicensesController : ControllerBase
{
    private readonly ILicenseService _licenseService;
    private readonly ILogger<LicensesController> _logger;

    public LicensesController(ILicenseService licenseService, ILogger<LicensesController> logger)
    {
        _licenseService = licenseService;
        _logger = logger;
    }

    [HttpGet("validate/{hardwareId}")]
    public async Task<IActionResult> ValidateLicense(string hardwareId)
    {
        try
        {
            var license = await _licenseService.ValidateLicenseAsync(hardwareId);
            if (license == null)
            {
                return Ok(new
                {
                    valid = false,
                    tier = "free",
                    rulePacks = new[] { "core_instability" },
                    message = "No paid license found. Using free tier."
                });
            }

            return Ok(new
            {
                valid = true,
                tier = license.Tier,
                rulePacks = System.Text.Json.JsonSerializer.Deserialize<string[]>(license.RulePacks),
                expiryDate = license.ExpiryDate,
                message = "License valid"
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error validating license");
            return StatusCode(500, new { valid = false, error = ex.Message });
        }
    }

    [HttpPost("create")]
    public async Task<IActionResult> CreateLicense([FromBody] CreateLicenseRequest request)
    {
        try
        {
            var licenseId = await _licenseService.CreateLicenseAsync(
                request.HardwareId,
                request.Tier,
                request.RulePacks,
                request.ExpiryDate
            );

            return Ok(new { success = true, licenseId, message = "License created successfully" });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error creating license");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }
}

public class CreateLicenseRequest
{
    public string HardwareId { get; set; } = "";
    public string Tier { get; set; } = "paid";
    public string[] RulePacks { get; set; } = Array.Empty<string>();
    public DateTime? ExpiryDate { get; set; }
}
