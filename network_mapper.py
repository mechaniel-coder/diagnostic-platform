"""
Network Mapper and Dependency Analyzer
Maps network topology and system dependencies
"""

from dataclasses import dataclass, field
from typing import List, Dict, Set, Optional
from datetime import datetime

@dataclass
class NetworkNode:
    """Single node in network"""
    node_id: str
    hostname: str
    ip_address: str
    node_type: str  # server, workstation, router, database, etc.
    online: bool = True
    last_seen: str = field(default_factory=lambda: datetime.now().isoformat())
    services: List[str] = field(default_factory=list)

@dataclass
class NetworkConnection:
    """Connection between two nodes"""
    source_id: str
    destination_id: str
    protocol: str  # tcp, udp, http, https, ssh, etc.
    port: int
    latency_ms: float
    is_bidirectional: bool = False
    type: str = "connection"  # connection, dependency, data_flow

@dataclass
class DependencyChain:
    """Impact chain if node fails"""
    primary_node: str
    affected_nodes: List[str]
    impact_severity: str  # critical, high, medium, low
    estimated_impact_time_minutes: int  # How long until impact felt
    mitigation_strategy: str

class NetworkMapper:
    """Map and analyze network topology and dependencies"""
    
    def __init__(self):
        self.nodes: Dict[str, NetworkNode] = {}
        self.connections: List[NetworkConnection] = []
        self.dependencies: Dict[str, List[str]] = {}
    
    def add_node(self, node: NetworkNode):
        """Add node to network map"""
        self.nodes[node.node_id] = node
    
    def add_connection(self, connection: NetworkConnection):
        """Add connection between nodes"""
        self.connections.append(connection)
        
        # Update dependencies
        if connection.destination_id not in self.dependencies:
            self.dependencies[connection.destination_id] = []
        
        if connection.source_id not in self.dependencies[connection.destination_id]:
            self.dependencies[connection.destination_id].append(connection.source_id)
    
    def discover_network_from_diagnostics(self, 
                                         client_id: str,
                                         diagnostics: Dict) -> Dict:
        """Discover network topology from connected systems"""
        
        network_info = diagnostics.get("network", {})
        connected_hosts = network_info.get("discovered_hosts", [])
        
        nodes_found = []
        connections_found = []
        
        # Build node map
        for host in connected_hosts:
            node = NetworkNode(
                node_id=host.get("hostname", host["ip"]),
                hostname=host.get("hostname", "Unknown"),
                ip_address=host["ip"],
                node_type=host.get("device_type", "unknown"),
                online=host.get("responding", True),
                services=host.get("open_ports", [])
            )
            self.add_node(node)
            nodes_found.append(node.node_id)
        
        # Build connection map
        for source in connected_hosts:
            for target in connected_hosts:
                if source["ip"] != target["ip"]:
                    # Check if connection possible
                    latency = source.get("latency_to", {}).get(target["ip"], 999)
                    
                    if latency < 999:  # Connected
                        conn = NetworkConnection(
                            source_id=source.get("hostname", source["ip"]),
                            destination_id=target.get("hostname", target["ip"]),
                            protocol="tcp",
                            port=443,
                            latency_ms=latency
                        )
                        self.add_connection(conn)
                        connections_found.append(conn)
        
        return {
            "nodes_discovered": len(nodes_found),
            "connections_mapped": len(connections_found),
            "nodes": nodes_found,
            "network_info": {
                "total_latency_ms": sum(c.latency_ms for c in connections_found),
                "average_latency_ms": sum(c.latency_ms for c in connections_found) / len(connections_found) if connections_found else 0
            }
        }
    
    def analyze_dependencies(self, system_id: str) -> DependencyChain:
        """Analyze impact if specific system goes down"""
        
        affected = self._trace_dependent_systems(system_id)
        
        # Calculate impact
        direct_dependencies = len(self.dependencies.get(system_id, []))
        
        if direct_dependencies == 0:
            severity = "low"
            impact_time = 0
        elif direct_dependencies <= 2:
            severity = "medium"
            impact_time = 30
        elif direct_dependencies <= 5:
            severity = "high"
            impact_time = 15
        else:
            severity = "critical"
            impact_time = 5
        
        return DependencyChain(
            primary_node=system_id,
            affected_nodes=affected,
            impact_severity=severity,
            estimated_impact_time_minutes=impact_time,
            mitigation_strategy=self._generate_mitigation(system_id, affected)
        )
    
    def _trace_dependent_systems(self, system_id: str) -> List[str]:
        """Find all systems dependent on given system"""
        
        affected = []
        visited = set()
        
        def trace(node_id: str):
            if node_id in visited:
                return
            visited.add(node_id)
            
            # Find systems that depend on this node
            for other_node, deps in self.dependencies.items():
                if node_id in deps and other_node not in visited:
                    affected.append(other_node)
                    trace(other_node)
        
        trace(system_id)
        return affected
    
    def _generate_mitigation(self, primary_node: str, affected_nodes: List[str]) -> str:
        """Generate mitigation strategy"""
        
        if not affected_nodes:
            return "No dependent systems - node failure impact limited"
        
        if len(affected_nodes) <= 2:
            return f"Implement redundancy for {primary_node} to ensure {len(affected_nodes)} dependent systems remain operational"
        
        return f"High-impact node: Implement immediate failover, redundancy, and monitoring for {len(affected_nodes)} dependent systems"
    
    def generate_network_diagram(self) -> Dict:
        """Generate network topology for visualization"""
        
        nodes = [
            {
                "id": n.node_id,
                "label": n.hostname,
                "type": n.node_type,
                "online": n.online,
                "ip": n.ip_address,
                "services": n.services
            }
            for n in self.nodes.values()
        ]
        
        edges = [
            {
                "source": c.source_id,
                "target": c.destination_id,
                "protocol": c.protocol,
                "port": c.port,
                "latency_ms": c.latency_ms
            }
            for c in self.connections
        ]
        
        return {
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "connection_count": len(edges)
        }
    
    def find_single_points_of_failure(self) -> List[Dict]:
        """Identify critical nodes with no redundancy"""
        
        spof = []
        
        for node_id, dependencies in self.dependencies.items():
            if len(dependencies) == 1:  # Only one path to this node
                spof.append({
                    "critical_node": node_id,
                    "single_dependency": dependencies[0],
                    "risk_level": "critical",
                    "recommendation": f"Implement redundancy or alternative path for {dependencies[0]}"
                })
        
        return spof
    
    def calculate_network_health(self) -> float:
        """Calculate overall network health (0-100)"""
        
        health = 100
        
        # Offline nodes impact
        offline = sum(1 for n in self.nodes.values() if not n.online)
        health -= offline * 5
        
        # High latency impact
        high_latency = sum(1 for c in self.connections if c.latency_ms > 100)
        health -= min(20, high_latency * 2)
        
        # Single points of failure
        spof = len(self.find_single_points_of_failure())
        health -= min(15, spof * 3)
        
        return max(0, min(100, health))
