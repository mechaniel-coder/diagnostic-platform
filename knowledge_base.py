"""
Knowledge Base System
Built-in wiki, AI-suggested articles, video tutorials, change logs
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from uuid import uuid4


@dataclass
class KBArticle:
    """Knowledge base article"""
    article_id: str = field(default_factory=lambda: f"kb_{uuid4().hex[:8]}")
    title: str = ""
    content: str = ""
    category: str = ""
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    related_articles: List[str] = field(default_factory=list)
    
    # Resources
    video_url: Optional[str] = None
    attachments: List[str] = field(default_factory=list)
    
    # Stats
    views: int = 0
    helpful_votes: int = 0
    not_helpful_votes: int = 0
    
    # Status
    published: bool = True
    author: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ChangeLog:
    """System change log entry"""
    log_id: str = field(default_factory=lambda: f"change_{uuid4().hex[:8]}")
    version: str = ""
    release_date: str = ""
    
    # Changes
    new_features: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)
    bug_fixes: List[str] = field(default_factory=list)
    breaking_changes: List[str] = field(default_factory=list)


class KnowledgeBase:
    """Manage knowledge base"""
    
    def __init__(self):
        self.articles: Dict[str, KBArticle] = {}
        self.changelogs: Dict[str, ChangeLog] = {}
    
    def create_article(self, article_data: Dict) -> KBArticle:
        """Create KB article"""
        article = KBArticle(
            title=article_data["title"],
            content=article_data["content"],
            category=article_data.get("category", "general"),
            tags=article_data.get("tags", []),
            video_url=article_data.get("video_url"),
            author=article_data.get("author", "system")
        )
        
        self.articles[article.article_id] = article
        return article
    
    def search_articles(self, query: str) -> List[KBArticle]:
        """Search knowledge base"""
        results = []
        query_lower = query.lower()
        
        for article in self.articles.values():
            if (query_lower in article.title.lower() or 
                query_lower in article.content.lower() or
                any(query_lower in tag.lower() for tag in article.tags)):
                results.append(article)
        
        return results
    
    def suggest_articles_for_issue(self, issue_description: str) -> List[KBArticle]:
        """AI-suggested articles based on issue"""
        # Simplified - in production use ML/NLP
        keywords = issue_description.lower().split()
        suggestions = []
        
        for article in self.articles.values():
            if any(keyword in article.title.lower() or keyword in article.content.lower() 
                   for keyword in keywords):
                suggestions.append(article)
        
        return suggestions[:5]
    
    def add_changelog(self, version: str, changes: Dict) -> ChangeLog:
        """Add version changelog"""
        changelog = ChangeLog(
            version=version,
            release_date=datetime.now().strftime("%Y-%m-%d"),
            new_features=changes.get("features", []),
            improvements=changes.get("improvements", []),
            bug_fixes=changes.get("fixes", []),
            breaking_changes=changes.get("breaking", [])
        )
        
        self.changelogs[changelog.log_id] = changelog
        return changelog
    
    def get_latest_changelogs(self, limit: int = 5) -> List[ChangeLog]:
        """Get recent changelogs"""
        return sorted(
            self.changelogs.values(),
            key=lambda x: x.release_date,
            reverse=True
        )[:limit]
