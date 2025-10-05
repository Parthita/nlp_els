import re
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dateutil import parser as date_parser

class NLPParser:
    """Parse natural language queries into structured intent + entities"""
    
    def __init__(self):
        self.intent_patterns = {
            "search": [
                r"\b(show|find|get|list|display|search)\b",
                r"\b(what|which|where)\b"
            ],
            "aggregate": [
                r"\b(count|sum|average|avg|total|statistics|stats)\b",
                r"\b(how many|number of)\b"
            ],
            "trend": [
                r"\b(trend|over time|timeline|history)\b",
                r"\b(by hour|by day|by week|hourly|daily|weekly)\b"
            ],
            "top": [
                r"\b(top|most|highest|largest|bottom|least)\b"
            ],
            "filter": [
                r"\b(failed|successful|error|warning|critical)\b",
                r"\b(from|by|in|with|containing)\b"
            ]
        }
        
        self.entity_patterns = {
            "event_type": {
                "login": ["login", "logon", "authentication", "auth"],
                "logout": ["logout", "logoff"],
                "failed_login": ["failed login", "login failure", "authentication failure"],
                "file_access": ["file access", "file open", "file read"],
                "network": ["network", "connection", "traffic"],
                "alert": ["alert", "detection", "threat"],
                "malware": ["malware", "virus", "trojan"],
                "intrusion": ["intrusion", "breach", "attack"]
            },
            "outcome": {
                "success": ["successful", "success", "succeeded"],
                "failure": ["failed", "failure", "unsuccessful"],
                "error": ["error", "exception"]
            },
            "severity": {
                "critical": ["critical", "severe"],
                "high": ["high", "important"],
                "medium": ["medium", "moderate"],
                "low": ["low", "minor"],
                "info": ["info", "informational"]
            },
            "user_type": {
                "admin": ["admin", "administrator", "root"],
                "user": ["user", "regular user"],
                "system": ["system", "service"]
            }
        }
        
        self.time_patterns = {
            r"last\s+(\d+)\s+(hour|hours|h)": lambda m: timedelta(hours=int(m.group(1))),
            r"last\s+(\d+)\s+(day|days|d)": lambda m: timedelta(days=int(m.group(1))),
            r"last\s+(\d+)\s+(week|weeks|w)": lambda m: timedelta(weeks=int(m.group(1))),
            r"last\s+(\d+)\s+(minute|minutes|min|m)": lambda m: timedelta(minutes=int(m.group(1))),
            r"today": lambda m: timedelta(days=1),
            r"yesterday": lambda m: timedelta(days=1),
            r"this\s+week": lambda m: timedelta(weeks=1),
            r"this\s+month": lambda m: timedelta(days=30)
        }
        
        self.field_synonyms = {
            "user": ["user", "username", "user.name", "user_name"],
            "source_ip": ["source ip", "src ip", "source address", "source.ip"],
            "dest_ip": ["destination ip", "dest ip", "dst ip", "destination.ip"],
            "hostname": ["host", "hostname", "host.name", "computer"],
            "process": ["process", "process.name", "executable"],
            "file": ["file", "filename", "file.path", "file.name"]
        }
    
    async def parse(self, nl_query: str, schema_service) -> Dict[str, Any]:
        """Parse natural language query into structured format"""
        query_lower = nl_query.lower()
        
        # Detect intent
        intent = self._detect_intent(query_lower)
        
        # Extract entities
        entities = self._extract_entities(query_lower, schema_service)
        
        # Extract time range
        time_range = self._extract_time_range(query_lower)
        
        # Extract filters
        filters = self._extract_filters(query_lower, schema_service)
        
        # Extract metrics/aggregations
        metrics = self._extract_metrics(query_lower)
        
        # Calculate ambiguity score
        ambiguity_score = self._calculate_ambiguity(intent, entities, filters)
        
        # Generate clarification if needed
        clarification_prompt = None
        if ambiguity_score > 0.7:
            clarification_prompt = self._generate_clarification(nl_query, entities)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(intent, entities, schema_service)
        
        return {
            "intent": intent,
            "entities": entities,
            "time_range": time_range,
            "filters": filters,
            "metrics": metrics,
            "ambiguity_score": ambiguity_score,
            "clarification_prompt": clarification_prompt,
            "suggestions": suggestions,
            "original_query": nl_query
        }
    
    def _detect_intent(self, query: str) -> str:
        """Detect query intent"""
        scores = {}
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query, re.IGNORECASE):
                    score += 1
            scores[intent] = score
        
        # Return intent with highest score, default to search
        max_intent = max(scores.items(), key=lambda x: x[1])
        return max_intent[0] if max_intent[1] > 0 else "search"
    
    def _extract_entities(self, query: str, schema_service) -> Dict[str, List[str]]:
        """Extract entities from query"""
        entities = {}
        
        for entity_type, synonyms in self.entity_patterns.items():
            matches = []
            for key, terms in synonyms.items():
                for term in terms:
                    if term in query:
                        matches.append(key)
                        break
            if matches:
                entities[entity_type] = matches
        
        return entities
    
    def _extract_time_range(self, query: str) -> Optional[Dict[str, str]]:
        """Extract time range from query"""
        for pattern, delta_func in self.time_patterns.items():
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                delta = delta_func(match)
                end_time = datetime.utcnow()
                start_time = end_time - delta
                
                return {
                    "start": start_time.isoformat() + "Z",
                    "end": end_time.isoformat() + "Z",
                    "range": str(delta)
                }
        
        # Default to last 24 hours if no time range found
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=24)
        return {
            "start": start_time.isoformat() + "Z",
            "end": end_time.isoformat() + "Z",
            "range": "24h"
        }
    
    def _extract_filters(self, query: str, schema_service) -> List[Dict[str, Any]]:
        """Extract field filters from query"""
        filters = []
        
        # Extract IP addresses
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ips = re.findall(ip_pattern, query)
        for ip in ips:
            filters.append({"field": "source.ip", "value": ip, "operator": "equals"})
        
        # Extract quoted strings (likely usernames or filenames)
        quoted_pattern = r'"([^"]+)"'
        quoted = re.findall(quoted_pattern, query)
        for q in quoted:
            # Try to infer field
            if "@" in q or "user" in query.lower():
                filters.append({"field": "user.name", "value": q, "operator": "equals"})
            else:
                filters.append({"field": "_search", "value": q, "operator": "contains"})
        
        return filters
    
    def _extract_metrics(self, query: str) -> List[str]:
        """Extract metrics/aggregation requests"""
        metrics = []
        
        if re.search(r"\bcount\b", query, re.IGNORECASE):
            metrics.append("count")
        if re.search(r"\baverage|avg\b", query, re.IGNORECASE):
            metrics.append("avg")
        if re.search(r"\bsum|total\b", query, re.IGNORECASE):
            metrics.append("sum")
        if re.search(r"\bmax|maximum|highest\b", query, re.IGNORECASE):
            metrics.append("max")
        if re.search(r"\bmin|minimum|lowest\b", query, re.IGNORECASE):
            metrics.append("min")
        
        return metrics if metrics else ["count"]
    
    def _calculate_ambiguity(self, intent: str, entities: Dict, filters: List) -> float:
        """Calculate ambiguity score (0-1)"""
        score = 0.0
        
        # Low confidence if no entities found
        if not entities:
            score += 0.3
        
        # Low confidence if multiple possible intents
        if intent == "search" and not filters:
            score += 0.2
        
        # Check for conflicting entities
        if "outcome" in entities and len(entities["outcome"]) > 1:
            score += 0.3
        
        return min(score, 1.0)
    
    def _generate_clarification(self, query: str, entities: Dict) -> str:
        """Generate clarification prompt"""
        if not entities:
            return "Could you please specify what type of events you're looking for? (e.g., logins, alerts, network activity)"
        
        if "outcome" in entities and len(entities["outcome"]) > 1:
            return f"Did you mean events that were {' or '.join(entities['outcome'])}?"
        
        return "Could you provide more details about your query?"
    
    def _generate_suggestions(self, intent: str, entities: Dict, schema_service) -> List[str]:
        """Generate query suggestions"""
        suggestions = []
        
        if intent == "search":
            suggestions.append("Add a time range filter (e.g., 'last 24 hours')")
            suggestions.append("Filter by specific user or IP address")
        
        if "event_type" in entities and "failed_login" in entities["event_type"]:
            suggestions.append("View by source IP to identify attackers")
            suggestions.append("Group by user to see targeted accounts")
        
        if not entities.get("severity"):
            suggestions.append("Filter by severity level (critical, high, medium, low)")
        
        return suggestions[:3]  # Return top 3 suggestions
    
    async def get_clarification_options(self, query: str, schema_service) -> List[Dict[str, Any]]:
        """Get disambiguation options"""
        query_lower = query.lower()
        options = []
        
        # Check for ambiguous event types
        if "login" in query_lower:
            options.append({
                "label": "Successful logins",
                "refinement": "event.outcome:success AND event.category:authentication"
            })
            options.append({
                "label": "Failed logins",
                "refinement": "event.outcome:failure AND event.category:authentication"
            })
            options.append({
                "label": "All login attempts",
                "refinement": "event.category:authentication"
            })
        
        # Check for ambiguous time ranges
        if not any(pattern in query_lower for pattern in ["last", "today", "yesterday", "hour", "day"]):
            options.append({
                "label": "Last 24 hours",
                "refinement": "time_range:24h"
            })
            options.append({
                "label": "Last 7 days",
                "refinement": "time_range:7d"
            })
        
        return options