using Discord;
using Discord.WebSocket;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Hosting;

namespace DiagnosticPlatform.DiscordBot.Services;

public class BotService : IHostedService
{
    private readonly DiscordSocketClient _client;
    private readonly CommandHandler _commandHandler;
    private readonly IConfiguration _configuration;

    public BotService(
        DiscordSocketClient client,
        CommandHandler commandHandler,
        IConfiguration configuration)
    {
        _client = client;
        _commandHandler = commandHandler;
        _configuration = configuration;

        _client.Log += LogAsync;
        _client.Ready += ReadyAsync;
    }

    public async Task StartAsync(CancellationToken cancellationToken)
    {
        var token = _configuration["Discord:BotToken"];
        if (string.IsNullOrEmpty(token) || token == "YOUR_BOT_TOKEN_HERE")
        {
            Console.ForegroundColor = ConsoleColor.Red;
            Console.WriteLine("ERROR: Discord bot token not configured!");
            Console.ResetColor();
            Console.WriteLine();
            Console.WriteLine("Please set your bot token in appsettings.json:");
            Console.WriteLine("  \"Discord\": { \"BotToken\": \"your_token_here\" }");
            Console.WriteLine();
            Console.WriteLine("Get your token from: https://discord.com/developers/applications");
            Console.WriteLine();
            return;
        }

        await _commandHandler.InitializeAsync();
        await _client.LoginAsync(TokenType.Bot, token);
        await _client.StartAsync();

        Console.WriteLine("Bot is starting up...");
    }

    public async Task StopAsync(CancellationToken cancellationToken)
    {
        await _client.LogoutAsync();
        await _client.StopAsync();
    }

    private Task LogAsync(LogMessage log)
    {
        Console.WriteLine($"[{log.Severity}] {log.Source}: {log.Message}");
        if (log.Exception != null)
            Console.WriteLine(log.Exception);

        return Task.CompletedTask;
    }

    private Task ReadyAsync()
    {
        Console.ForegroundColor = ConsoleColor.Green;
        Console.WriteLine($"✓ Bot is connected as {_client.CurrentUser}");
        Console.ResetColor();
        Console.WriteLine($"  Serving {_client.Guilds.Count} server(s)");
        Console.WriteLine();
        Console.WriteLine("Available commands:");
        Console.WriteLine("  !diagnostic <reportId> - Display diagnostic report");
        Console.WriteLine("  !assign <reportId> @tech - Assign to technician");
        Console.WriteLine("  !status <reportId> - Show report status");
        Console.WriteLine("  !queue - Show pending reports");
        Console.WriteLine("  !help - Show command help");
        Console.WriteLine();

        return Task.CompletedTask;
    }
}
