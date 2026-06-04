using DiagnosticPlatform.Server.Models;

namespace DiagnosticPlatform.Server.Services;

public interface ITechnicianService
{
    Task<List<TechnicianEntity>> GetAvailableTechniciansAsync();
    Task<int> CreateTechnicianAsync(string name, string? email, string? discordId);
}
