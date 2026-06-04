using Microsoft.AspNetCore.Mvc;
using DiagnosticPlatform.Server.Services;

namespace DiagnosticPlatform.Server.Controllers;

[ApiController]
[Route("api/[controller]")]
public class RulePacksController : ControllerBase
{
    private readonly IRulePackService _rulePackService;
    private readonly ILogger<RulePacksController> _logger;

    public RulePacksController(IRulePackService rulePackService, ILogger<RulePacksController> logger)
    {
        _rulePackService = rulePackService;
        _logger = logger;
    }

    [HttpGet("{tier}")]
    public async Task<IActionResult> GetRulePacksForTier(string tier)
    {
        try
        {
            var rulePacks = await _rulePackService.GetRulePacksForTierAsync(tier);
            return Ok(new { success = true, rulePacks, count = rulePacks.Count });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving rule packs");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }

    [HttpGet("list")]
    public async Task<IActionResult> GetAllRulePacks()
    {
        try
        {
            var rulePacks = await _rulePackService.GetAllRulePacksAsync();
            return Ok(new { success = true, rulePacks, count = rulePacks.Count });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving rule packs");
            return StatusCode(500, new { success = false, error = ex.Message });
        }
    }
}
