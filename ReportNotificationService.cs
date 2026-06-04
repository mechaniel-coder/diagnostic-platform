using Discord;
using Discord.WebSocket;
using Microsoft.Extensions.Configuration;

namespace DiagnosticPlatform.DiscordBot.Services;

public class ReportNotificationService
{
    private readonly DiscordSocketClient _client;
    private readonly IConfiguration _configuration;

    public ReportNotificationService(DiscordSocketClient client, IConfiguration configuration)
    {
        _client = client;
        _configuration = configuration;
    }

    public async Task NotifyNewReportAsync(string reportId, string severity, string summary)
    {
        var channelIdStr = _configuration["Discord:NotificationChannelId"];
        if (string.IsNullOrEmpty(channelIdStr) || channelIdStr == "YOUR_NOTIFICATION_CHANNEL_ID")
        {
            Console.WriteLine("Warning: Notification channel not configured");
            return;
        }

        if (!ulong.TryParse(channelIdStr, out var channelId))
        {
            Console.WriteLine($"Warning: Invalid notification channel ID: {channelIdStr}");
            return;
        }

        var channel = _client.GetChannel(channelId) as IMessageChannel;
        if (channel == null)
        {
            Console.WriteLine($"Warning: Could not find notification channel {channelId}");
            return;
        }

        var color = severity.ToLower() switch
        {
            "critical" => Color.Red,
            "high" => Color.Orange,
            "medium" => Color.Gold,
            _ => Color.Blue
        };

        var embed = new EmbedBuilder()
            .WithTitle("🔔 New Diagnostic Report")
            .WithColor(color)
            .WithDescription($"**{summary}**")
            .AddField("Report ID", $"`{reportId}`", inline: true)
            .AddField("Severity", severity.ToUpper(), inline: true)
            .AddField("Action", "Use `!diagnostic " + reportId.Substring(0, 8) + "` to view details")
            .WithCurrentTimestamp()
            .Build();

        await channel.SendMessageAsync(embed: embed);

        // Mention technician role for urgent reports
        if (severity.ToLower() == "critical")
        {
            var roleId = _configuration["Discord:TechnicianRoleId"];
            if (!string.IsNullOrEmpty(roleId) && ulong.TryParse(roleId, out var role))
            {
                await channel.SendMessageAsync($"<@&{role}> - Urgent diagnostic requires attention!");
            }
        }
    }
}
