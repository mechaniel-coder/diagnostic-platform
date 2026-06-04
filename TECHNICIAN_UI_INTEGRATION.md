# Remote Session UI Integration Guide

## 📋 Overview

The Technician Dashboard has been enhanced with remote session management capabilities enabling technicians to remotely connect to client computers and execute diagnostic/repair commands.

## 🎯 UI Components Added

### 1. Remote Session Button (MainWindow Header)
- **Location**: Header toolbar - "🔗 Remote Session"
- **Function**: Opens the Remote Session Manager window
- **Command**: `StartRemoteSessionCommand`

### 2. Remote Session Manager Window (New)
- **File**: `RemoteSessionWindow.xaml` & `RemoteSessionWindow.xaml.cs`
- **Purpose**: Complete remote session management interface
- **Features**:
  - Session creation and status monitoring
  - Access code generation and display
  - Client system information display
  - Command selection and execution
  - Session lifecycle management (pause, resume, end)

## 🏗️ Architecture

### Component Structure

```
MainWindow.xaml
    ├── Header Bar (60px)
    │   └── "🔗 Remote Session" Button → Opens RemoteSessionWindow
    │
    └── [Existing content unchanged]

RemoteSessionWindow.xaml
    ├── Header (60px)
    │   ├── Title: "Remote Session Manager"
    │   └── Status Indicator
    │
    ├── Content Area (2 columns)
    │   ├── Left Panel (350px) - Session Control
    │   │   ├── SESSION DETAILS
    │   │   │   ├── Session ID
    │   │   │   ├── Access Code (with copy button)
    │   │   │   ├── Status
    │   │   │   ├── Duration
    │   │   │   └── Expiration Time
    │   │   │
    │   │   ├── CONNECTED CLIENT
    │   │   │   ├── Hostname
    │   │   │   ├── OS
    │   │   │   ├── Memory
    │   │   │   └── Connection Type
    │   │   │
    │   │   └── Action Buttons
    │   │       ├── Pause Session
    │   │       ├── Resume Session
    │   │       └── End Session
    │   │
    │   └── Right Panel - Command Execution
    │       ├── AVAILABLE COMMANDS
    │       │   ├── Command selector dropdown
    │       │   ├── Command details button
    │       │   └── Description display
    │       │
    │       ├── COMMAND PARAMETERS
    │       │   └── Dynamic parameter input fields
    │       │
    │       └── Risk Level + Execute Button
    │
    └── Footer (50px)
        ├── Last action time
        └── Close button
```

### Class Hierarchy

```
RemoteSessionWindow
    └── DataContext: RemoteSessionViewModel
        ├── Properties
        │   ├── SessionId, AccessCode, SessionStatus
        │   ├── ClientHostname, ClientOS, ClientMemory
        │   ├── SelectedCommand, CommandDescription
        │   ├── CommandParameters (ObservableCollection<CommandParameter>)
        │   └── LastActionTime
        │
        ├── Commands (ICommand)
        │   ├── CopyAccessCodeCommand
        │   ├── ShowCommandDetailsCommand
        │   ├── ExecuteCommandCommand
        │   ├── PauseCommand
        │   ├── ResumeCommand
        │   └── EndSessionCommand
        │
        └── Methods
            ├── GenerateAccessCode()
            ├── UpdateCommandDetails()
            ├── ExecuteCommand()
            ├── PauseSession(), ResumeSession(), EndSession()
            └── OnPropertyChanged()

CommandParameter
    ├── Name (string)
    └── Value (string)

RelayCommand (ICommand)
    ├── _execute (Action<object>)
    └── _canExecute (Predicate<object>)
```

## 🚀 Usage Flow

### Technician Workflow

1. **Open Technician Dashboard**
   - See existing reports in queue
   
2. **Click "🔗 Remote Session" Button**
   - RemoteSessionWindow opens
   - New session created automatically
   - 6-digit access code generated
   
3. **Share Access Code with Client**
   - Click "📋 Copy" button
   - Paste in email, chat, phone call, etc.
   - Client enters code on their computer
   
4. **Monitor Client Connection**
   - SESSION DETAILS panel shows session info
   - CONNECTED CLIENT panel shows client system info
   - Real-time status updates
   
5. **Execute Remote Commands**
   - Select command from dropdown
   - View command details
   - Fill in required parameters
   - Click "▶ Execute Command"
   - View results in real-time
   
6. **End Session**
   - Click "❌ End Session" when done
   - Session logs saved
   - Window closes
   - Return to main dashboard

### Available Commands

| Command | Description | Risk | Parameters |
|---------|-------------|------|-----------|
| `clear_cache` | Clear temp files/caches | Low | cache_type |
| `restart_service` | Restart Windows service | Medium | service_name |
| `kill_process` | Terminate process | Medium | process_name |
| `run_command` | Execute command | **Critical** | command, shell |
| `download_file` | Download file to client | Medium | url, destination |
| `repair_file` | Run SFC/DISM | High | file_path |
| `update_driver` | Update device driver | Medium | device_id |
| `modify_registry` | Modify registry | **Critical** | key_path, value_name, value_data |
| `install_software` | Install software | High | package_name, installer_path |
| `uninstall_software` | Uninstall software | Medium | package_name |

## 💻 Implementation Details

### Files Created

1. **RemoteSessionWindow.xaml** (600+ lines)
   - Complete UI layout
   - Data binding to ViewModel
   - Responsive design with dark theme
   - Professional styling matching existing dashboard

2. **RemoteSessionWindow.xaml.cs** (400+ lines)
   - `RemoteSessionWindow` class (window code-behind)
   - `RemoteSessionViewModel` class (MVVM ViewModel)
   - `CommandParameter` class (parameter model)
   - `RelayCommand` class (ICommand implementation)

3. **MainWindow.xaml** (Modified)
   - Added "🔗 Remote Session" button to header
   - Positioned between header and existing buttons
   - Preserves all existing functionality

### Files to Create (Next Steps)

1. **MainViewModel.xaml.cs Addition**
   - Need to add `StartRemoteSessionCommand` property
   - Implement command to open RemoteSessionWindow
   ```csharp
   public RelayCommand StartRemoteSessionCommand { get; }
   
   // In constructor:
   StartRemoteSessionCommand = new RelayCommand(_ => OpenRemoteSessionWindow());
   
   private void OpenRemoteSessionWindow()
   {
       RemoteSessionWindow window = new RemoteSessionWindow();
       window.Owner = Application.Current.MainWindow;
       window.ShowDialog();
   }
   ```

### Data Binding

**One-Way Binding (Display Only)**
- `{Binding SessionId}`
- `{Binding ClientHostname}`
- `{Binding SessionStatus}`
- `{Binding LastActionTime}`

**Two-Way Binding (Interactive)**
- `{Binding SelectedCommand}`
- `{Binding CommandParameters}`

**Converter Binding (Computed)**
- `{Binding SessionStatusColor}`
- `{Binding RiskLevelColor}`
- `{Binding StatusColor}`

## 🎨 Styling

### Color Scheme (Maintaining Dashboard Consistency)
- **Background**: `#1E1E1E`
- **Panels**: `#252526`
- **Borders**: `#3E3E42`
- **Text**: `White`, `#CCCCCC`, `#858585`
- **Accent (Green)**: `#4EC9B0`
- **Accent (Blue)**: `#007ACC`
- **Error**: `#F48771`

### Font Family
- **Default**: Segoe UI
- **Monospace**: Consolas (for code/IDs)

### Window Settings
- **Size**: 900x700
- **Resizing**: Disabled (NoResize)
- **Position**: Centered on parent
- **Owner**: MainWindow

## 🔌 API Integration (Backend)

### REST Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/remote/session/create` | POST | Create new session |
| `/api/remote/session/join` | POST | Client joins with code |
| `/api/remote/session/{id}` | GET | Get session status |
| `/api/remote/session/{id}/command` | POST | Queue command execution |
| `/api/remote/session/{id}/pause` | POST | Pause session |
| `/api/remote/session/{id}/resume` | POST | Resume session |
| `/api/remote/session/{id}/complete` | POST | End session |
| `/api/remote/session/{id}/logs` | GET | Get activity logs |
| `/api/remote/fixes/available` | GET | List available commands |
| `ws://api/remote/ws/{id}` | WebSocket | Real-time communication |

### Implementation Steps

1. **In RemoteSessionViewModel Constructor:**
   ```csharp
   // Call backend to create session
   var httpClient = new HttpClient();
   var response = await httpClient.PostAsJsonAsync(
       "http://localhost:8000/api/remote/session/create",
       new { 
           client_id = "user@example.com",
           technician_id = "tech@company.com",
           connection_type = "remote_web"
       }
   );
   ```

2. **WebSocket Connection:**
   ```csharp
   // Connect to real-time WebSocket
   var ws = await WebSocketClientFactory.ConnectAsync(
       $"ws://localhost:8000/api/remote/ws/{SessionId}"
   );
   ```

3. **Command Execution:**
   ```csharp
   // Send command via PUT/POST
   var response = await httpClient.PostAsJsonAsync(
       $"http://localhost:8000/api/remote/session/{SessionId}/command",
       new { 
           command_type = SelectedCommand,
           payload = GetCommandParameters()
       }
   );
   ```

## ✅ Testing Checklist

- [ ] Remote Session button appears in dashboard header
- [ ] Clicking button opens RemoteSessionWindow
- [ ] Window displays session details correctly
- [ ] Access code is 6 digits
- [ ] Copy button works
- [ ] Command dropdown shows 10 commands
- [ ] Selecting command updates parameters
- [ ] Risk level indicator changes per command
- [ ] Execute button triggers command
- [ ] Pause/Resume buttons work
- [ ] End Session button closes window
- [ ] All bindings update correctly
- [ ] No crashes or exceptions
- [ ] UI responsive and keyboard accessible

## 🔒 Security Considerations

1. **Access Code**
   - Only show full code in UI (encrypted in transit)
   - Auto-hide after 5 minutes for security
   - One-time use only

2. **Command Execution**
   - Show risk level warning for Critical commands
   - Require confirmation for dangerous operations
   - Log all commands and results

3. **WebSocket**
   - Use WSS (secure WebSocket) in production
   - Validate session token with each message
   - Implement rate limiting

4. **Data Protection**
   - HTTPS only for API calls
   - TLS 1.2+ required
   - Encrypt sensitive data in logs

## 📚 Code Examples

### Opening Remote Session from MainViewModel

```csharp
public class MainViewModel : INotifyPropertyChanged
{
    public RelayCommand StartRemoteSessionCommand { get; }
    
    public MainViewModel()
    {
        // ... existing code ...
        
        StartRemoteSessionCommand = new RelayCommand(_ =>
        {
            RemoteSessionWindow window = new RemoteSessionWindow();
            window.Owner = Application.Current.MainWindow;
            window.ShowDialog();
        });
    }
}
```

### Creating Session in ViewModel

```csharp
private async void InitializeSession()
{
    try
    {
        using (var client = new HttpClient())
        {
            var response = await client.PostAsJsonAsync(
                "http://localhost:8000/api/remote/session/create",
                new 
                { 
                    client_id = "user@example.com",
                    technician_id = "technician@company.com",
                    connection_type = "remote_web"
                }
            );
            
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var data = JsonConvert.DeserializeObject<dynamic>(json);
                
                SessionId = data.session_id;
                AccessCode = data.access_code;
                ExpiresAt = data.expires_at;
            }
        }
    }
    catch (Exception ex)
    {
        MessageBox.Show($"Error creating session: {ex.Message}");
    }
}
```

## 🎓 Next Steps

1. **Update MainViewModel**
   - Add `StartRemoteSessionCommand`
   - Implement session creation logic

2. **Add HTTP Client Wrapper**
   - Create RemoteSessionApiClient class
   - Handle authentication
   - Implement retry logic

3. **Add WebSocket Handler**
   - Real-time command transportation
   - Live status updates
   - Connection recovery

4. **Add Error Handling**
   - User-friendly error messages
   - Graceful disconnection
   - Session recovery

5. **Add Unit Tests**
   - ViewModel tests
   - API integration tests
   - Command execution tests

---

**UI Integration Status**: ✅ Complete (XAML & ViewModel created)  
**Backend Integration**: ⏳ Pending (API client needed)  
**Testing**: ⏳ Pending  
**Documentation**: ✅ Complete (this guide)
