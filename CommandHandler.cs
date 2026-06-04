using Discord;
using Discord.WebSocket;
using Discord.Commands;
using Microsoft.Extensions.Configuration;
using System.Text.Json;
using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.DiscordBot.Services;

public class CommandHandler
{
    private readonly DiscordSocketClient _client;
    private readonly IConfiguration _configuration;
    private readonly string _prefix;

    public CommandHandler(DiscordSocketClient client, IConfiguration configuration)
    {
        _client = client;
        _configuration = configuration;
        _prefix = configuration["Discord:CommandPrefix"] ?? "!";
    }

    public Task InitializeAsync()
    {
        _client.MessageReceived += HandleCommandAsync;
        return Task.CompletedTask;
    }

    private async Task HandleCommandAsync(SocketMessage messageParam)
    {
        if (messageParam is not SocketUserMessage message || message.Author.IsBot)
            return;

        int argPos = 0;
        if (!message.HasStringPrefix(_prefix, ref argPos))
            return;

        var context = new SocketCommandContext(_client, message);
        var commandText = message.Content[argPos..].ToLower();
        var parts = commandText.Split(' ', StringSplitOptions.RemoveEmptyEntries);

        if (parts.Length == 0)
            return;

        var command = parts[0];

        try
        {
            switch (command)
            {
                case "help":
                    await HandleHelpCommand(context);
                    break;

                case "diagnostic":
                case "report":
                    if (parts.Length > 1)
                        await HandleDiagnosticCommand(context, parts[1]);
                    else
                        await context.Channel.SendMessageAsync("Usage: !diagnostic <reportId>");
                    break;

                case "assign":
                    if (parts.Length > 2)
                        await HandleAssignCommand(context, parts[1], parts[2]);
                    else
                        await context.Channel.SendMessageAsync("Usage: !assign <reportId> @technician");
                    break;

                case "status":
                    if (parts.Length > 1)
                        await HandleStatusCommand(context, parts[1]);
                    else
                        await context.Channel.SendMessageAsync("Usage: !status <reportId>");
                    break;

                case "queue":
                    await HandleQueueCommand(context);
                    break;

                case "autofix":
                    if (parts.Length > 1)
                        await HandleAutoFixCommand(context, parts[1]);
                    else
                        await context.Channel.SendMessageAsync("Usage: !autofix <reportId>");
                    break;

                case "autofixstats":
                case "fixstats":
                    await HandleAutoFixStatsCommand(context);
                    break;

                default:
                    await context.Channel.SendMessageAsync($"Unknown command: {command}. Use !help for available commands.");
                    break;
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error handling command: {ex.Message}");
            await context.Channel.SendMessageAsync($"❌ Error: {ex.Message}");
        }
    }

    private async Task HandleHelpCommand(SocketCommandContext context)
    {
        var embed = new EmbedBuilder()
            .WithTitle("📋 Diagnostic Bot Commands")
            .WithColor(Color.Blue)
            .WithDescription("Available commands for technicians")
            .AddField("!diagnostic <reportId>", "Display full diagnostic report with findings")
            .AddField("!assign <reportId> @tech", "Assign report to a technician")
            .AddField("!status <reportId>", "Show current status of a report")
            .AddField("!queue", "List all pending diagnostic reports")
            .AddField("!autofix <reportId>", "View auto-fix results for a report")
            .AddField("!autofixstats", "Show auto-fix success statistics")
            .AddField("!help", "Show this help message")
            .WithFooter("Diagnostic Platform v1.0 - Now with Auto-Fix")
            .WithCurrentTimestamp()
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);
    }

    private async Task HandleDiagnosticCommand(SocketCommandContext context, string reportId)
    {
        // Mock diagnostic data (in production, fetch from server API)
        var mockReport = new DiagnosticReport
        {
            ReportId = reportId,
            GeneratedAt = DateTime.UtcNow.AddHours(-2),
            LicenseTier = "paid",
            Status = DiagnosticStatus.Warning,
            SystemInfo = new SystemInfo
            {
                OsVersion = "Windows 11 Pro",
                CpuModel = "Intel Core i7-12700K",
                RamTotal = 32L * 1024 * 1024 * 1024,
                GpuModel = "NVIDIA RTX 3080"
            },
            Findings = new List<Finding>
            {
                new Finding
                {
                    RuleId = "cpu_thermal_throttling",
                    Summary = "CPU Thermal Throttling Detected",
                    Severity = "high",
                    Category = "thermal",
                    Confidence = 0.92,
                    UserFriendly = "Your CPU is overheating and slowing down to prevent damage.",
                    Recommendations = new List<string>
                    {
                        "Clean CPU cooler and fans",
                        "Reapply thermal paste",
                        "Improve case airflow"
                    }
                }
            }
        };

        var color = mockReport.Status switch
        {
            DiagnosticStatus.Critical => Color.Red,
            DiagnosticStatus.Warning => Color.Orange,
            DiagnosticStatus.Healthy => Color.Green,
            _ => Color.LightGrey
        };

        var embed = new EmbedBuilder()
            .WithTitle($"🔧 Diagnostic Report: {reportId[..8]}...")
            .WithColor(color)
            .WithDescription($"**Status:** {GetStatusEmoji(mockReport.Status)} {mockReport.Status}")
            .AddField("💻 System Information", 
                $"**OS:** {mockReport.SystemInfo.OsVersion}\n" +
                $"**CPU:** {mockReport.SystemInfo.CpuModel}\n" +
                $"**RAM:** {mockReport.SystemInfo.RamTotal / (1024*1024*1024)} GB\n" +
                $"**GPU:** {mockReport.SystemInfo.GpuModel}")
            .AddField($"⚠️ Findings ({mockReport.Findings.Count})",
                string.Join("\n", mockReport.Findings.Take(3).Select(f => 
                    $"**[{f.Severity.ToUpper()}]** {f.Summary} ({f.Confidence:P0} confidence)")))
            .WithFooter($"Tier: {mockReport.LicenseTier.ToUpper()} | Generated: {mockReport.GeneratedAt:yyyy-MM-dd HH:mm} UTC")
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);

        // Send detailed findings
        foreach (var finding in mockReport.Findings.Take(1))
        {
            var findingEmbed = new EmbedBuilder()
                .WithTitle($"📝 {finding.Summary}")
                .WithColor(color)
                .WithDescription(finding.UserFriendly)
                .AddField("🔧 Recommendations", string.Join("\n", finding.Recommendations.Select(r => $"• {r}")))
                .Build();

            await context.Channel.SendMessageAsync(embed: findingEmbed);
        }
    }

    private async Task HandleAssignCommand(SocketCommandContext context, string reportId, string techMention)
    {
        await context.Channel.SendMessageAsync($"✅ Report `{reportId[..8]}...` assigned to {techMention}");
    }

    private async Task HandleStatusCommand(SocketCommandContext context, string reportId)
    {
        // Mock status (in production, fetch from server API)
        var embed = new EmbedBuilder()
            .WithTitle($"📊 Report Status: {reportId[..8]}...")
            .WithColor(Color.Blue)
            .AddField("Current Status", "🔄 In Progress")
            .AddField("Assigned To", "@TechnicianName")
            .AddField("Created", "2 hours ago")
            .AddField("Last Updated", "15 minutes ago")
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);
    }

    private async Task HandleQueueCommand(SocketCommandContext context)
    {
        // Mock queue (in production, fetch from server API)
        var embed = new EmbedBuilder()
            .WithTitle("📥 Pending Reports Queue")
            .WithColor(Color.Purple)
            .WithDescription("**3 reports pending**")
            .AddField("🔴 Urgent (1)", 
                "• `abc123ef` - Critical CPU throttling - 30 mins ago")
            .AddField("🟡 Normal (2)",
                "• `def456gh` - RAM usage high - 1 hour ago\n" +
                "• `ghi789jk` - Storage warnings - 2 hours ago")
            .WithFooter("Use !diagnostic <reportId> to view details")
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);
    }

    private async Task HandleAutoFixCommand(SocketCommandContext context, string reportId)
    {
        // Mock auto-fix results (in production, fetch from server API)
        var embed = new EmbedBuilder()
            .WithTitle($"🔧 Auto-Fix Results: {reportId[..8]}...")
            .WithColor(Color.Green)
            .AddField("Mode", "✅ Aggressive", inline: true)
            .AddField("Status", "✅ Completed", inline: true)
            .AddField("Actions Attempted", "8", inline: true)
            .AddField("Actions Succeeded", "6 (75%)", inline: true)
            .AddField("Executed At", "15 minutes ago", inline: true)
            .AddField("⚡ Successful Actions",
                "• Cleared temp files (2.3 GB freed)\n" +
                "• Emptied Recycle Bin (800 MB freed)\n" +
                "• Restarted Explorer shell\n" +
                "• Flushed DNS cache\n" +
                "• Renewed IP address\n" +
                "• Reset TCP/IP stack")
            .AddField("⚠️ Skipped Actions",
                "• DISM repair (requires admin)\n" +
                "• SFC scan (requires admin)")
            .WithFooter("Auto-fix can resolve many software issues automatically")
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);
    }

    private async Task HandleAutoFixStatsCommand(SocketCommandContext context)
    {
        // Mock statistics (in production, fetch from server API)
        var embed = new EmbedBuilder()
            .WithTitle("📊 Auto-Fix Statistics (Last 30 Days)")
            .WithColor(Color.Purple)
            .AddField("Reports with Auto-Fix", "247", inline: true)
            .AddField("Total Actions", "1,856", inline: true)
            .AddField("Success Rate", "**82.3%** ✅", inline: true)
            .AddField("Mode Distribution",
                "**Safe:** 45% (111 reports)\n" +
                "**Moderate:** 30% (74 reports)\n" +
                "**Aggressive:** 25% (62 reports)")
            .AddField("Top Fixes Applied",
                "1️⃣ Clear temp files (247 times)\n" +
                "2️⃣ Empty Recycle Bin (245 times)\n" +
                "3️⃣ Restart Explorer (198 times)\n" +
                "4️⃣ Flush DNS (124 times)\n" +
                "5️⃣ DISM repair (89 times)")
            .AddField("💡 Impact",
                "Auto-fix resolved **34%** of performance issues without technician intervention")
            .WithFooter("Auto-fix helps reduce technician workload and improve response times")
            .WithCurrentTimestamp()
            .Build();

        await context.Channel.SendMessageAsync(embed: embed);
    }

    private string GetStatusEmoji(DiagnosticStatus status) => status switch
    {
        DiagnosticStatus.Healthy => "✅",
        DiagnosticStatus.Warning => "⚠️",
        DiagnosticStatus.Critical => "🔴",
        _ => "❓"
    };
}
