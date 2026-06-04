using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public interface IRulePackService
{
    Task<List<RulePackEntity>> GetRulePacksForTierAsync(string tier);
    Task<List<RulePackEntity>> GetAllRulePacksAsync();
}
