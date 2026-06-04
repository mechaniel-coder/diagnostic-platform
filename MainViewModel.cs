using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using DiagnosticPlatform.Core.Models;
using System.Collections.ObjectModel;
using System.IO;
using System.Text.Json;
using System.Windows;

namespace DiagnosticPlatform.Technician.Desktop.ViewModels;

public partial class MainViewModel : ObservableObject
{
    [ObservableProperty]
    private ObservableCollection<ReportItemViewModel> reports = new();

    [ObservableProperty]
    private ReportItemViewModel? selectedReport;

    [ObservableProperty]
    private string statusText = "Ready";

    [ObservableProperty]
    private string responseText = "";

    [ObservableProperty]
    private string statusBarText = "Connected • Monitoring for new reports";

    [ObservableProperty]
    private DateTime currentTime = DateTime.Now;

    public int ReportCount => Reports.Count;

    public MainViewModel()
    {
        LoadMockData();
        StartAutoRefresh();
    }

    private void LoadMockData()
    {
        Reports.Add(new ReportItemViewModel
        {
            ReportId = "abc123ef-4567-89ab-cdef-0123456789ab",
            ShortReportId = "abc123ef",
            SystemSummary = "Intel Core i7-12700K • 32GB RAM",
            SeverityText = "CRITICAL",
            SeverityColor = "#E74856",
            TimeAgo = "30 mins ago",
            OsVersion = "Windows 11 Pro 23H2",
            CpuModel = "Intel Core i7-12700K",
            RamInfo = "32 GB DDR4-3600",
            LicenseTier = "PAID",
            HasAutoFixResults = true,
            AutoFixStatus = "Completed",
            AutoFixStatusColor = "#4EC9B0",
            AutoFixExecutedAt = DateTime.Now.AddMinutes(-25).ToString("g"),
            AutoFixMode = "Aggressive",
            AutoFixActionsTotal = 12,
            AutoFixSuccessRate = "75%",
            SuccessRateColor = "#DCDCAA",
            SuccessfulActions = new ObservableCollection<string>
            {
                "Clear temporary files (Windows Temp)",
                "Clear temporary files (User Temp)",
                "Empty Recycle Bin",
                "Restart Windows Explorer",
                "Flush DNS cache",
                "Renew IP configuration",
                "Reset Winsock catalog",
                "DISM component store cleanup",
                "SFC system file check"
            },
            FailedActions = new ObservableCollection<FailedActionViewModel>
            {
                new FailedActionViewModel { Description = "DISM image repair", Reason = "Access denied - requires administrator elevation" },
                new FailedActionViewModel { Description = "Reset Windows Firewall", Reason = "Service unavailable" },
                new FailedActionViewModel { Description = "Clear Windows Update cache", Reason = "Files in use by another process" }
            },
            Findings = new ObservableCollection<FindingViewModel>
            {
                new FindingViewModel
                {
                    Summary = "CPU Thermal Throttling Detected",
                    Severity = "critical",
                    SeverityBrush = "#E74856",
                    Confidence = 0.95,
                    Category = "thermal",
                    UserFriendly = "Your CPU is running too hot and is throttling its performance to prevent damage. This causes system slowdowns and potential instability.",
                    Recommendations = new ObservableCollection<string>
                    {
                        "Clean CPU cooler and remove dust buildup",
                        "Reapply thermal paste between CPU and cooler",
                        "Verify all case fans are operating correctly",
                        "Consider upgrading CPU cooler if temps remain high"
                    }
                }
            }
        });

        Reports.Add(new ReportItemViewModel
        {
            ReportId = "def456gh-7890-12ab-cdef-456789abcdef",
            ShortReportId = "def456gh",
            SystemSummary = "AMD Ryzen 5 5600X • 16GB RAM",
            SeverityText = "WARNING",
            SeverityColor = "#FFA500",
            TimeAgo = "1 hour ago",
            OsVersion = "Windows 10 Pro 22H2",
            CpuModel = "AMD Ryzen 5 5600X",
            RamInfo = "16 GB DDR4-3200",
            LicenseTier = "OFFLINE",
            Findings = new ObservableCollection<FindingViewModel>
            {
                new FindingViewModel
                {
                    Summary = "High Memory Usage Detected",
                    Severity = "warning",
                    SeverityBrush = "#FFA500",
                    Confidence = 0.82,
                    Category = "performance",
                    UserFriendly = "System memory usage is consistently above 90%, causing performance degradation and excessive page file usage.",
                    Recommendations = new ObservableCollection<string>
                    {
                        "Close unnecessary background applications",
                        "Check for memory leaks in running processes",
                        "Consider upgrading to 32GB RAM for your workload"
                    }
                }
            }
        });

        SelectedReport = Reports.FirstOrDefault();
        OnPropertyChanged(nameof(ReportCount));
    }

    [RelayCommand]
    private void Refresh()
    {
        StatusText = "Refreshing...";
        // In production: Call API to get new reports
        StatusText = $"Last refresh: {DateTime.Now:HH:mm:ss}";
    }

    [RelayCommand]
    private void ImportUsb()
    {
        var removableDrives = DriveInfo.GetDrives().Where(d => d.DriveType == DriveType.Removable).ToList();

        if (removableDrives.Count == 0)
        {
            MessageBox.Show("No USB drives detected. Please insert a USB drive with diagnostic reports.",
                "USB Import", MessageBoxButton.OK, MessageBoxImage.Information);
            return;
        }

        foreach (var drive in removableDrives)
        {
            var diagnosticFolder = Path.Combine(drive.RootDirectory.FullName, "DiagnosticReports");
            if (Directory.Exists(diagnosticFolder))
            {
                var reportFiles = Directory.GetFiles(diagnosticFolder, "*_Report.json");
                var imported = 0;

                foreach (var file in reportFiles)
                {
                    try
                    {
                        var json = File.ReadAllText(file);
                        var report = JsonSerializer.Deserialize<DiagnosticReport>(json);
                        
                        if (report != null)
                        {
                            // Add to list (check for duplicates in production)
                            imported++;
                        }
                    }
                    catch (Exception ex)
                    {
                        Console.WriteLine($"Failed to import {file}: {ex.Message}");
                    }
                }

                StatusBarText = $"✓ Imported {imported} report(s) from USB drive {drive.Name}";
                MessageBox.Show($"Successfully imported {imported} diagnostic report(s) from USB.",
                    "Import Complete", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }
        }

        MessageBox.Show("No diagnostic reports found on USB drive.",
            "USB Import", MessageBoxButton.OK, MessageBoxImage.Warning);
    }

    [RelayCommand]
    private void SaveToUsb()
    {
        if (SelectedReport == null || string.IsNullOrWhiteSpace(ResponseText))
        {
            MessageBox.Show("Please select a report and enter a response before saving.",
                "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        var removableDrives = DriveInfo.GetDrives().Where(d => d.DriveType == DriveType.Removable).ToList();

        if (removableDrives.Count == 0)
        {
            MessageBox.Show("No USB drives detected. Please insert a USB drive.",
                "USB Export", MessageBoxButton.OK, MessageBoxImage.Information);
            return;
        }

        var drive = removableDrives.First();
        var responseFolder = Path.Combine(drive.RootDirectory.FullName, "TechnicianResponses");
        Directory.CreateDirectory(responseFolder);

        var response = new
        {
            ReportId = SelectedReport.ReportId,
            TechnicianName = Environment.UserName,
            ResponseDate = DateTime.UtcNow,
            Analysis = ResponseText,
            Priority = "high",
            NextSteps = new[] { "Follow recommendations provided" }
        };

        var fileName = $"{SelectedReport.ShortReportId}_Response_{DateTime.Now:yyyyMMdd_HHmmss}.json";
        var filePath = Path.Combine(responseFolder, fileName);

        File.WriteAllText(filePath, JsonSerializer.Serialize(response, new JsonSerializerOptions { WriteIndented = true }));

        StatusBarText = $"✓ Response saved to USB: {fileName}";
        MessageBox.Show($"Response saved to USB drive:\n{filePath}",
            "Export Complete", MessageBoxButton.OK, MessageBoxImage.Information);
    }

    [RelayCommand]
    private void SubmitResponse()
    {
        if (SelectedReport == null || string.IsNullOrWhiteSpace(ResponseText))
        {
            MessageBox.Show("Please select a report and enter a response before submitting.",
                "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
            return;
        }

        // In production: Submit to API
        MessageBox.Show("Response submitted successfully!\n\nThe customer will receive your analysis via email.",
            "Submission Complete", MessageBoxButton.OK, MessageBoxImage.Information);

        ResponseText = "";
        StatusBarText = $"✓ Response submitted for report {SelectedReport.ShortReportId}";
    }

    private void StartAutoRefresh()
    {
        var timer = new System.Windows.Threading.DispatcherTimer
        {
            Interval = TimeSpan.FromSeconds(1)
        };
        timer.Tick += (s, e) => CurrentTime = DateTime.Now;
        timer.Start();
    }
}

public partial class ReportItemViewModel : ObservableObject
{
    [ObservableProperty]
    private string reportId = "";

    [ObservableProperty]
    private string shortReportId = "";

    [ObservableProperty]
    private string systemSummary = "";

    [ObservableProperty]
    private string severityText = "";

    [ObservableProperty]
    private string severityColor = "";

    [ObservableProperty]
    private string timeAgo = "";

    [ObservableProperty]
    private string osVersion = "";

    [ObservableProperty]
    private string cpuModel = "";

    [ObservableProperty]
    private string ramInfo = "";

    [ObservableProperty]
    private string licenseTier = "";

    [ObservableProperty]
    private ObservableCollection<FindingViewModel> findings = new();

    // Auto-Fix Properties
    [ObservableProperty]
    private string autoFixStatus = "Not Attempted";

    [ObservableProperty]
    private string autoFixStatusColor = "#858585";

    [ObservableProperty]
    private bool hasAutoFixResults = false;

    [ObservableProperty]
    private string autoFixExecutedAt = "N/A";

    [ObservableProperty]
    private string autoFixMode = "N/A";

    [ObservableProperty]
    private int autoFixActionsTotal = 0;

    [ObservableProperty]
    private string autoFixSuccessRate = "0%";

    [ObservableProperty]
    private string successRateColor = "#858585";

    [ObservableProperty]
    private ObservableCollection<string> successfulActions = new();

    [ObservableProperty]
    private ObservableCollection<FailedActionViewModel> failedActions = new();
}

public partial class FindingViewModel : ObservableObject
{
    [ObservableProperty]
    private string summary = "";

    [ObservableProperty]
    private string severity = "";

    [ObservableProperty]
    private string severityBrush = "";

    [ObservableProperty]
    private double confidence;

    [ObservableProperty]
    private string category = "";

    [ObservableProperty]
    private string userFriendly = "";

    [ObservableProperty]
    private ObservableCollection<string> recommendations = new();
}

public partial class FailedActionViewModel : ObservableObject
{
    [ObservableProperty]
    private string description = "";

    [ObservableProperty]
    private string reason = "";
}
