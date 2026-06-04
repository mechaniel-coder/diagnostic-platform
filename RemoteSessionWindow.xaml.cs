using System;
using System.Windows;
using System.Collections.ObjectModel;
using System.Windows.Media;

namespace DiagnosticPlatform.Technician.Desktop.Views
{
    /// <summary>
    /// Interaction logic for RemoteSessionWindow.xaml
    /// </summary>
    public partial class RemoteSessionWindow : Window
    {
        public RemoteSessionWindow()
        {
            InitializeComponent();
            this.DataContext = new RemoteSessionViewModel();
        }

        private void CloseButton_Click(object sender, RoutedEventArgs e)
        {
            this.Close();
        }
    }

    /// <summary>
    /// ViewModel for Remote Session Management
    /// Handles all remote session operations and communication with backend API
    /// </summary>
    public class RemoteSessionViewModel : System.ComponentModel.INotifyPropertyChanged
    {
        private string _sessionId;
        private string _accessCode;
        private string _sessionStatus = "Waiting for client...";
        private string _clientHostname = "N/A";
        private string _clientOS = "N/A";
        private string _clientMemory = "N/A";
        private string _connectionType = "Remote Web";
        private string _sessionDuration = "00:00:00";
        private string _expiresAt;
        private string _selectedCommand;
        private string _commandDescription = "Select a command to see details";
        private string _commandRiskLevel;
        private string _lastActionTime = "Waiting...";
        private string _selectedExecutionTarget = "client";
        private bool _isCommandApproved;

        public event System.ComponentModel.PropertyChangedEventHandler PropertyChanged;

        public RemoteSessionViewModel()
        {
            // Initialize commands
            AvailableCommands = new ObservableCollection<string>
            {
                "clear_cache",
                "clear_temp_files",
                "flush_dns",
                "reset_network_stack",
                "restart_service",
                "kill_process",
                "run_command",
                "download_file",
                "repair_file",
                "system_file_check",
                "repair_component_store",
                "check_disk",
                "repair_disk",
                "reset_windows_update",
                "update_driver",
                "modify_registry",
                "enable_firewall",
                "reset_firewall",
                "update_antivirus",
                "quick_malware_scan",
                "full_malware_scan",
                "reset_hosts_file",
                "disable_smbv1",
                "install_software",
                "uninstall_software"
            };

            ExecutionTargets = new ObservableCollection<string>
            {
                "client",
                "server",
                "auto"
            };

            CommandParameters = new ObservableCollection<CommandParameter>();
            
            // Generate demo session data
            SessionId = Guid.NewGuid().ToString().Substring(0, 13);
            AccessCode = GenerateAccessCode();
            ExpiresAt = DateTime.Now.AddHours(2).ToString("yyyy-MM-dd HH:mm:ss");
            
            // Initialize commands
            CopyAccessCodeCommand = new RelayCommand(_ => CopyAccessCode());
            ShowCommandDetailsCommand = new RelayCommand(_ => ShowCommandDetails());
            ExecuteCommandCommand = new RelayCommand(_ => ExecuteCommand());
            PauseCommand = new RelayCommand(_ => PauseSession());
            ResumeCommand = new RelayCommand(_ => ResumeSession());
            EndSessionCommand = new RelayCommand(_ => EndSession());
        }

        public string SessionId
        {
            get { return _sessionId; }
            set { _sessionId = value; OnPropertyChanged(nameof(SessionId)); }
        }

        public string AccessCode
        {
            get { return _accessCode; }
            set { _accessCode = value; OnPropertyChanged(nameof(AccessCode)); }
        }

        public string SessionStatus
        {
            get { return _sessionStatus; }
            set { _sessionStatus = value; OnPropertyChanged(nameof(SessionStatus)); }
        }

        public Brush SessionStatusColor
        {
            get
            {
                return SessionStatus.Contains("Waiting") ? new SolidColorBrush(Color.FromArgb(255, 244, 135, 113)) :
                       SessionStatus.Contains("Active") ? new SolidColorBrush(Color.FromArgb(255, 78, 201, 176)) :
                       new SolidColorBrush(Color.FromArgb(255, 156, 220, 254));
            }
        }

        public string ClientHostname
        {
            get { return _clientHostname; }
            set { _clientHostname = value; OnPropertyChanged(nameof(ClientHostname)); }
        }

        public string ClientOS
        {
            get { return _clientOS; }
            set { _clientOS = value; OnPropertyChanged(nameof(ClientOS)); }
        }

        public string ClientMemory
        {
            get { return _clientMemory; }
            set { _clientMemory = value; OnPropertyChanged(nameof(ClientMemory)); }
        }

        public string ConnectionType
        {
            get { return _connectionType; }
            set { _connectionType = value; OnPropertyChanged(nameof(ConnectionType)); }
        }

        public string SessionDuration
        {
            get { return _sessionDuration; }
            set { _sessionDuration = value; OnPropertyChanged(nameof(SessionDuration)); }
        }

        public string ExpiresAt
        {
            get { return _expiresAt; }
            set { _expiresAt = value; OnPropertyChanged(nameof(ExpiresAt)); }
        }

        public string SelectedCommand
        {
            get { return _selectedCommand; }
            set
            {
                _selectedCommand = value;
                OnPropertyChanged(nameof(SelectedCommand));
                UpdateCommandDetails();
            }
        }

        public string CommandDescription
        {
            get { return _commandDescription; }
            set { _commandDescription = value; OnPropertyChanged(nameof(CommandDescription)); }
        }

        public string CommandRiskLevel
        {
            get { return _commandRiskLevel; }
            set { _commandRiskLevel = value; OnPropertyChanged(nameof(CommandRiskLevel)); }
        }

        public Brush RiskLevelColor
        {
            get
            {
                return CommandRiskLevel?.Contains("Low") ?? false ? new SolidColorBrush(Color.FromArgb(255, 181, 206, 168)) :
                       CommandRiskLevel?.Contains("Medium") ?? false ? new SolidColorBrush(Color.FromArgb(255, 206, 145, 120)) :
                       CommandRiskLevel?.Contains("High") ?? false ? new SolidColorBrush(Color.FromArgb(255, 244, 135, 113)) :
                       new SolidColorBrush(Color.FromArgb(255, 248, 113, 113));
            }
        }

        public string StatusIndicator
        {
            get { return "● Active Session"; }
        }

        public Brush StatusColor
        {
            get { return new SolidColorBrush(Color.FromArgb(255, 78, 201, 176)); } // Green
        }

        public string LastActionTime
        {
            get { return _lastActionTime; }
            set { _lastActionTime = value; OnPropertyChanged(nameof(LastActionTime)); }
        }

        public string SelectedExecutionTarget
        {
            get { return _selectedExecutionTarget; }
            set { _selectedExecutionTarget = value; OnPropertyChanged(nameof(SelectedExecutionTarget)); }
        }

        public bool IsCommandApproved
        {
            get { return _isCommandApproved; }
            set { _isCommandApproved = value; OnPropertyChanged(nameof(IsCommandApproved)); }
        }

        public ObservableCollection<string> AvailableCommands { get; }
        public ObservableCollection<string> ExecutionTargets { get; }
        public ObservableCollection<CommandParameter> CommandParameters { get; }

        // Commands
        public System.Windows.Input.ICommand CopyAccessCodeCommand { get; }
        public System.Windows.Input.ICommand ShowCommandDetailsCommand { get; }
        public System.Windows.Input.ICommand ExecuteCommandCommand { get; }
        public System.Windows.Input.ICommand PauseCommand { get; }
        public System.Windows.Input.ICommand ResumeCommand { get; }
        public System.Windows.Input.ICommand EndSessionCommand { get; }

        private string GenerateAccessCode()
        {
            Random random = new Random();
            return random.Next(100000, 999999).ToString();
        }

        private void CopyAccessCode()
        {
            System.Windows.Clipboard.SetText(AccessCode);
            LastActionTime = $"✓ Access code copied to clipboard ({DateTime.Now:HH:mm:ss})";
        }

        private void ShowCommandDetails()
        {
            // Command details would be shown here
            LastActionTime = $"Showing details for {SelectedCommand} ({DateTime.Now:HH:mm:ss})";
        }

        private void UpdateCommandDetails()
        {
            // Update command parameters and description based on selected command
            CommandParameters.Clear();

            switch (SelectedCommand)
            {
                case "clear_cache":
                    CommandDescription = "Clear temporary files, DNS cache, and browser caches from the system";
                    CommandRiskLevel = "Risk: Low";
                    CommandParameters.Add(new CommandParameter { Name = "Cache Type", Value = "temp" });
                    break;

                case "clear_temp_files":
                    CommandDescription = "Remove temporary files to free up disk space.";
                    CommandRiskLevel = "Risk: Low";
                    break;

                case "flush_dns":
                    CommandDescription = "Flush the DNS resolver cache.";
                    CommandRiskLevel = "Risk: Low";
                    break;

                case "reset_network_stack":
                    CommandDescription = "Reset Winsock and TCP/IP stack (may require reboot).";
                    CommandRiskLevel = "Risk: Medium";
                    break;

                case "restart_service":
                    CommandDescription = "Stop and restart a Windows service. Be careful with critical services.";
                    CommandRiskLevel = "Risk: Medium";
                    CommandParameters.Add(new CommandParameter { Name = "Service Name", Value = "Windows Update" });
                    break;

                case "kill_process":
                    CommandDescription = "Force terminate a running process. May cause data loss if not careful.";
                    CommandRiskLevel = "Risk: Medium";
                    CommandParameters.Add(new CommandParameter { Name = "Process Name", Value = "explorer.exe" });
                    break;

                case "run_command":
                    CommandDescription = "Execute arbitrary command on the client system. Highest risk operation.";
                    CommandRiskLevel = "Risk: Critical";
                    CommandParameters.Add(new CommandParameter { Name = "Command", Value = "ipconfig /all" });
                    CommandParameters.Add(new CommandParameter { Name = "Shell", Value = "cmd" });
                    break;

                case "repair_file":
                    CommandDescription = "Repair a specific system file (SFC/DISM on Windows).";
                    CommandRiskLevel = "Risk: Medium";
                    CommandParameters.Add(new CommandParameter { Name = "File Path", Value = "" });
                    break;

                case "system_file_check":
                    CommandDescription = "Run system file integrity check (SFC or OS equivalent).";
                    CommandRiskLevel = "Risk: Medium";
                    CommandParameters.Add(new CommandParameter { Name = "Mode", Value = "full" });
                    break;

                case "repair_component_store":
                    CommandDescription = "Repair Windows component store (DISM).";
                    CommandRiskLevel = "Risk: High";
                    break;

                case "check_disk":
                    CommandDescription = "Check disk health without making changes.";
                    CommandRiskLevel = "Risk: Medium";
                    CommandParameters.Add(new CommandParameter { Name = "Target", Value = "system" });
                    break;

                case "repair_disk":
                    CommandDescription = "Repair disk errors (may require reboot).";
                    CommandRiskLevel = "Risk: Critical";
                    CommandParameters.Add(new CommandParameter { Name = "Target", Value = "system" });
                    break;

                case "reset_windows_update":
                    CommandDescription = "Reset Windows Update services and cache.";
                    CommandRiskLevel = "Risk: High";
                    break;

                case "modify_registry":
                    CommandDescription = "Modify registry keys. Can break the system if incorrect values are used.";
                    CommandRiskLevel = "Risk: Critical";
                    CommandParameters.Add(new CommandParameter { Name = "Key Path", Value = "HKLM\\SOFTWARE" });
                    CommandParameters.Add(new CommandParameter { Name = "Value Name", Value = "" });
                    CommandParameters.Add(new CommandParameter { Name = "Value Data", Value = "" });
                    break;

                case "enable_firewall":
                    CommandDescription = "Enable the system firewall.";
                    CommandRiskLevel = "Risk: Medium";
                    break;

                case "reset_firewall":
                    CommandDescription = "Reset firewall rules to defaults.";
                    CommandRiskLevel = "Risk: High";
                    break;

                case "update_antivirus":
                    CommandDescription = "Update antivirus definitions.";
                    CommandRiskLevel = "Risk: Low";
                    break;

                case "quick_malware_scan":
                    CommandDescription = "Run a quick malware scan.";
                    CommandRiskLevel = "Risk: Medium";
                    break;

                case "full_malware_scan":
                    CommandDescription = "Run a full system malware scan.";
                    CommandRiskLevel = "Risk: High";
                    break;

                case "reset_hosts_file":
                    CommandDescription = "Reset hosts file to default entries.";
                    CommandRiskLevel = "Risk: High";
                    break;

                case "disable_smbv1":
                    CommandDescription = "Disable legacy SMBv1 protocol.";
                    CommandRiskLevel = "Risk: High";
                    break;

                default:
                    CommandDescription = $"Details for {SelectedCommand} command";
                    CommandRiskLevel = "Risk: Medium";
                    break;
            }
        }

        private void ExecuteCommand()
        {
            var approvalText = IsCommandApproved ? "Approved" : "Not Approved";
            LastActionTime = $"✓ Command '{SelectedCommand}' executed via {SelectedExecutionTarget} ({approvalText}) ({DateTime.Now:HH:mm:ss})";
            // API call to execute command would go here
        }

        private void PauseSession()
        {
            SessionStatus = "Paused";
            LastActionTime = $"Session paused ({DateTime.Now:HH:mm:ss})";
        }

        private void ResumeSession()
        {
            SessionStatus = "Active";
            LastActionTime = $"Session resumed ({DateTime.Now:HH:mm:ss})";
        }

        private void EndSession()
        {
            SessionStatus = "Ended";
            LastActionTime = $"Session ended ({DateTime.Now:HH:mm:ss})";
            // Close window after 1 second
            System.Threading.Tasks.Task.Delay(1000).ContinueWith(_ =>
            {
                Application.Current.Dispatcher.Invoke(() =>
                {
                    Window window = Application.Current.MainWindow;
                    // Find and close the remote session window
                    foreach (Window w in Application.Current.Windows)
                    {
                        if (w is RemoteSessionWindow rsw)
                        {
                            rsw.Close();
                            break;
                        }
                    }
                });
            });
        }

        protected void OnPropertyChanged(string propertyName)
        {
            PropertyChanged?.Invoke(this, new System.ComponentModel.PropertyChangedEventArgs(propertyName));
        }
    }

    public class CommandParameter : System.ComponentModel.INotifyPropertyChanged
    {
        private string _name;
        private string _value;

        public string Name
        {
            get { return _name; }
            set { _name = value; OnPropertyChanged(nameof(Name)); }
        }

        public string Value
        {
            get { return _value; }
            set { _value = value; OnPropertyChanged(nameof(Value)); }
        }

        public event System.ComponentModel.PropertyChangedEventHandler PropertyChanged;

        protected void OnPropertyChanged(string propertyName)
        {
            PropertyChanged?.Invoke(this, new System.ComponentModel.PropertyChangedEventArgs(propertyName));
        }
    }

    public class RelayCommand : System.Windows.Input.ICommand
    {
        private Action<object> _execute;
        private Predicate<object> _canExecute;

        public RelayCommand(Action<object> execute, Predicate<object> canExecute = null)
        {
            _execute = execute;
            _canExecute = canExecute;
        }

        public event EventHandler CanExecuteChanged
        {
            add { System.Windows.Input.CommandManager.RequerySuggested += value; }
            remove { System.Windows.Input.CommandManager.RequerySuggested -= value; }
        }

        public bool CanExecute(object parameter)
        {
            return _canExecute == null || _canExecute(parameter);
        }

        public void Execute(object parameter)
        {
            _execute(parameter);
        }
    }
}
