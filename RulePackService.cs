using Microsoft.EntityFrameworkCore;
using DiagnosticPlatform.Server.Data;
using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public class RulePackService : IRulePackService
{
    private readonly DiagnosticDbContext _context;

    public RulePackService(DiagnosticDbContext context)
    {
        _context = context;
    }

    public async Task<List<RulePackEntity>> GetRulePacksForTierAsync(string tier)
    {
        var normalizedTier = tier.ToLower();
        
        // Free tier gets only free packs
        if (normalizedTier == "free")
        {
            return await _context.RulePacks
                .Where(rp => rp.Tier == "free" && rp.IsActive)
                .ToListAsync();
        }

        // Paid and higher tiers get free + paid packs
        return await _context.RulePacks
            .Where(rp => (rp.Tier == "free" || rp.Tier == "paid") && rp.IsActive)
            .ToListAsync();
    }

    public async Task<List<RulePackEntity>> GetAllRulePacksAsync()
    {
        return await _context.RulePacks
            .Where(rp => rp.IsActive)
            .ToListAsync();
    }
}
