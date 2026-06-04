using Microsoft.EntityFrameworkCore;
using DiagnosticPlatform.Server.Data;
using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public class TechnicianService : ITechnicianService
{
    private readonly DiagnosticDbContext _context;

    public TechnicianService(DiagnosticDbContext context)
    {
        _context = context;
    }

    public async Task<List<TechnicianEntity>> GetAvailableTechniciansAsync()
    {
        return await _context.Technicians
            .Where(t => t.IsActive)
            .ToListAsync();
    }

    public async Task<int> CreateTechnicianAsync(string name, string? email, string? discordId)
    {
        var technician = new TechnicianEntity
        {
            Name = name,
            Email = email,
            DiscordId = discordId,
            IsActive = true
        };

        _context.Technicians.Add(technician);
        await _context.SaveChangesAsync();

        return technician.Id;
    }
}
