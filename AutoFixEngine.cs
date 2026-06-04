using System.Diagnostics;
using System.Security.Principal;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;

namespace DiagnosticPlatform.Client.Paid.AutoFix;

public enum AutoFixMode
{
    Safe,
    Moderate,
    Aggressive
}

public sealed class AutoFixResult
{
    public string RuleId { get; init; } = string.Empty;
    public string Summary { get; init; } = string.Empty;
    public bool Attempted { get; set; }
    public bool Success { get; set; }
    public List<string> ActionsRun { get; } = new();
    public List<string> Errors { get; } = new();
}

public sealed class AutoFixEngine
{
    public List<AutoFixResult> Run(IEnumerable<Finding> findings, AutoFixMode mode)
    {
        var results = new List<AutoFixResult>();
        var isAdmin = IsRunningAsAdmin();

        foreach (var finding in findings)
        {
            var result = new AutoFixResult
            {
                RuleId = finding.RuleId,
                Summary = finding.Summary
            };

            var actions = GetActionsForFinding(finding, mode);
            if (!actions.Any())
            {
                results.Add(result);
                continue;
            }

            result.Attempted = true;

            foreach (var action in actions)
            {
                if (action.RequiresAdmin && !isAdmin)
                {
                    result.Errors.Add($"Admin required: {action.Description}");
                    continue;
                }

                if (RunPowerShell(action.Command, out var error))
                {
                    result.ActionsRun.Add(action.Description);
                }
                else
                {
                    result.Errors.Add($"{action.Description}: {error}");
                }
            }

            result.Success = result.Attempted && !result.Errors.Any();
            results.Add(result);
        }

        return results;
    }

    public static bool CanAutoFix(Finding finding)
    {
        if (finding == null)
            return false;

        return GetActionsForFinding(finding, AutoFixMode.Safe).Any();
    }

    private static List<AutoFixAction> GetActionsForFinding(Finding finding, AutoFixMode mode)
    {
        return finding.RuleId switch
        {
            "ram_low_free_memory" => GetPerformanceActions(mode),
            "ram_memory_warning" => GetPerformanceActions(mode),
            "memory_bottleneck_excessive_paging" => GetPerformanceActions(mode),
            "pagefile_excessive_usage" => GetPerformanceActions(mode),
            "excessive_processes" => GetPerformanceActions(mode),
            "cpu_high_load_sustained" => GetPerformanceActions(mode),
            "excessive_context_switching" => GetPerformanceActions(mode),
            "high_context_switching_cpu_thrashing" => GetPerformanceActions(mode),
            "cpu_single_thread_bottleneck" => GetPerformanceActions(mode),
            "too_many_programs_competing_cpu_time" => GetPerformanceActions(mode),
            "storage_high_usage" => GetStorageActions(mode),
            "storage_critical_low" => GetStorageActions(mode),
            "network_connectivity_failure" => GetNetworkActions(mode),
            "dns_resolution_failure" => GetNetworkActions(mode),
            "network_latency_high" => GetNetworkActions(mode),
            "network_latency_excessive" => GetNetworkActions(mode),
            "network_adapter_errors" => GetNetworkActions(mode),
            "network_firewall_disabled" => GetSecurityActions(mode),
            "application_errors_elevated" => GetStabilityActions(mode),
            "system_errors_elevated" => GetStabilityActions(mode),
            "critical_eventlog_errors_high" => GetStabilityActions(mode),
            _ => finding.Category.Equals("performance", StringComparison.OrdinalIgnoreCase)
                ? GetPerformanceActions(mode)
                : new List<AutoFixAction>()
        };
    }

    private static List<AutoFixAction> GetPerformanceActions(AutoFixMode mode)
    {
        var actions = new List<AutoFixAction>
        {
            new AutoFixAction("Clear temp files", "Remove-Item -Path \"$env:TEMP\\*\" -Recurse -Force -ErrorAction SilentlyContinue; Remove-Item -Path \"$env:WINDIR\\Temp\\*\" -Recurse -Force -ErrorAction SilentlyContinue", RequiresAdmin: true),
            new AutoFixAction("Empty Recycle Bin", "Clear-RecycleBin -Force -ErrorAction SilentlyContinue", RequiresAdmin: false),
            new AutoFixAction("Restart Explorer shell", "Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue; Start-Process explorer", RequiresAdmin: false)
        };

        if (mode == AutoFixMode.Aggressive)
        {
            actions.Add(new AutoFixAction("Repair Windows image (DISM)", "Dism.exe /Online /Cleanup-Image /RestoreHealth", RequiresAdmin: true));
            actions.Add(new AutoFixAction("System file check (SFC)", "sfc /scannow", RequiresAdmin: true));
        }

        return actions;
    }

    private static List<AutoFixAction> GetStorageActions(AutoFixMode mode)
    {
        var actions = new List<AutoFixAction>
        {
            new AutoFixAction("Clear temp files", "Remove-Item -Path \"$env:TEMP\\*\" -Recurse -Force -ErrorAction SilentlyContinue; Remove-Item -Path \"$env:WINDIR\\Temp\\*\" -Recurse -Force -ErrorAction SilentlyContinue", RequiresAdmin: true),
            new AutoFixAction("Empty Recycle Bin", "Clear-RecycleBin -Force -ErrorAction SilentlyContinue", RequiresAdmin: false)
        };

        if (mode != AutoFixMode.Safe)
        {
            actions.Add(new AutoFixAction("Component cleanup (DISM)", "Dism.exe /Online /Cleanup-Image /StartComponentCleanup", RequiresAdmin: true));
        }

        if (mode == AutoFixMode.Aggressive)
        {
            actions.Add(new AutoFixAction("Clear Windows Update cache", "Stop-Service wuauserv,bits -Force; Remove-Item -Path \"$env:WINDIR\\SoftwareDistribution\\Download\\*\" -Recurse -Force -ErrorAction SilentlyContinue; Start-Service wuauserv,bits", RequiresAdmin: true));
        }

        return actions;
    }

    private static List<AutoFixAction> GetNetworkActions(AutoFixMode mode)
    {
        var actions = new List<AutoFixAction>
        {
            new AutoFixAction("Flush DNS cache", "ipconfig /flushdns", RequiresAdmin: true),
            new AutoFixAction("Renew IP address", "ipconfig /renew", RequiresAdmin: true)
        };

        if (mode != AutoFixMode.Safe)
        {
            actions.Add(new AutoFixAction("Reset Winsock catalog", "netsh winsock reset", RequiresAdmin: true));
            actions.Add(new AutoFixAction("Reset TCP/IP stack", "netsh int ip reset", RequiresAdmin: true));
        }

        return actions;
    }

    private static List<AutoFixAction> GetSecurityActions(AutoFixMode mode)
    {
        var actions = new List<AutoFixAction>
        {
            new AutoFixAction("Enable Windows Firewall", "Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True", RequiresAdmin: true)
        };

        if (mode == AutoFixMode.Aggressive)
        {
            actions.Add(new AutoFixAction("Reset firewall rules", "netsh advfirewall reset", RequiresAdmin: true));
        }

        return actions;
    }

    private static List<AutoFixAction> GetStabilityActions(AutoFixMode mode)
    {
        var actions = new List<AutoFixAction>();

        if (mode == AutoFixMode.Aggressive)
        {
            actions.Add(new AutoFixAction("Repair Windows image (DISM)", "Dism.exe /Online /Cleanup-Image /RestoreHealth", RequiresAdmin: true));
            actions.Add(new AutoFixAction("System file check (SFC)", "sfc /scannow", RequiresAdmin: true));
        }

        return actions;
    }

    private static bool RunPowerShell(string command, out string error)
    {
        try
        {
            var escaped = command.Replace("\"", "\\\"");
            var psi = new ProcessStartInfo
            {
                FileName = "powershell.exe",
                Arguments = $"-NoProfile -ExecutionPolicy Bypass -Command \"{escaped}\"",
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true
            };

            using var process = Process.Start(psi);
            if (process == null)
            {
                error = "Failed to start PowerShell";
                return false;
            }

            var stdErr = process.StandardError.ReadToEnd();
            process.WaitForExit();

            if (process.ExitCode != 0)
            {
                error = string.IsNullOrWhiteSpace(stdErr) ? $"Exit code {process.ExitCode}" : stdErr.Trim();
                return false;
            }

            error = string.Empty;
            return true;
        }
        catch (Exception ex)
        {
            error = ex.Message;
            return false;
        }
    }

    private static bool IsRunningAsAdmin()
    {
        using var identity = WindowsIdentity.GetCurrent();
        var principal = new WindowsPrincipal(identity);
        return principal.IsInRole(WindowsBuiltInRole.Administrator);
    }

    private sealed record AutoFixAction(string Description, string Command, bool RequiresAdmin);
}
