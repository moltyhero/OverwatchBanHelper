"""
Ban suggestion logic
"""


class BanSuggester:
    def __init__(self):
        pass
    
    def suggest_bans(self, hero_stats, team_picks, num_suggestions=5, use_threat_score=True):
        """
        Suggest heroes to ban based on hero statistics and team picks
        
        Args:
            hero_stats: dict of {hero_name: {'winrate': float, 'pickrate': float, 'threat_score': float}}
                       OR dict of {hero_name: winrate} for backward compatibility
            team_picks: list of hero names already picked by team
            num_suggestions: number of heroes to suggest
            use_threat_score: if True, prioritize by threat score; if False, use winrate only
        
        Returns:
            list of tuples (hero_name, stats_dict, reason)
        """
        suggestions = []
        
        # Handle backward compatibility - convert simple winrate dict to stats dict
        if hero_stats and isinstance(list(hero_stats.values())[0], (int, float)):
            hero_stats = {
                hero: {
                    'winrate': wr,
                    'pickrate': 10.0,  # Default pickrate
                    'threat_score': (wr - 50.0) * 10.0
                }
                for hero, wr in hero_stats.items()
            }
        
        # Filter out heroes already picked by team
        available_heroes = {
            hero: stats for hero, stats in hero_stats.items() 
            if hero not in team_picks
        }
        
        # Sort by threat score or winrate
        if use_threat_score:
            sorted_heroes = sorted(
                available_heroes.items(), 
                key=lambda x: x[1]['threat_score'], 
                reverse=True
            )
        else:
            sorted_heroes = sorted(
                available_heroes.items(), 
                key=lambda x: x[1]['winrate'], 
                reverse=True
            )
        
        # Get top N heroes
        for i, (hero, stats) in enumerate(sorted_heroes[:num_suggestions]):
            reason = self._get_ban_reason(hero, stats, i+1, use_threat_score)
            suggestions.append((hero, stats, reason))
        
        return suggestions
    
    def _get_ban_reason(self, hero, stats, rank, use_threat_score=True):
        """Generate reason for banning a hero"""
        winrate = stats['winrate']
        pickrate = stats['pickrate']
        threat_score = stats['threat_score']
        
        if use_threat_score:
            # Provide context based on both metrics
            if threat_score > 100:
                return f"High threat: {winrate:.1f}% WR, {pickrate:.1f}% pick rate"
            elif threat_score > 50:
                return f"Moderate threat: {winrate:.1f}% WR, {pickrate:.1f}% pick rate"
            elif threat_score > 0:
                return f"Above average: {winrate:.1f}% WR, {pickrate:.1f}% pick rate"
            else:
                return f"{winrate:.1f}% WR, {pickrate:.1f}% pick rate"
        else:
            # Winrate-only reasons
            if winrate >= 54:
                return f"Very high winrate ({winrate:.1f}%)"
            elif winrate >= 52:
                return f"High winrate ({winrate:.1f}%)"
            elif winrate >= 50:
                return f"Above average ({winrate:.1f}%)"
            else:
                return f"Winrate: {winrate:.1f}%"
    
    def get_ban_priority_score(self, hero, winrate, team_picks, role_priority=None):
        """
        Calculate a priority score for banning a hero
        Higher score = higher priority to ban
        
        Args:
            hero: hero name
            winrate: hero's winrate on this map
            team_picks: list of heroes picked by team
            role_priority: optional dict of role weights
        
        Returns:
            float priority score
        """
        # Base score from winrate
        score = winrate
        
        # Penalty if picked by team (should not ban)
        if hero in team_picks:
            score = 0
        
        # Could add more sophisticated logic here:
        # - Counter-pick analysis
        # - Role priority (e.g., prioritize banning supports)
        # - Meta considerations
        
        return score
    
    def format_suggestion_text(self, suggestions):
        """
        Format ban suggestions as readable text
        
        Args:
            suggestions: list of tuples (hero_name, stats_dict, reason)
        
        Returns:
            formatted string
        """
        if not suggestions:
            return "No ban suggestions available."
        
        lines = ["📊 Recommended Bans:\n"]
        
        for i, (hero, stats, reason) in enumerate(suggestions, 1):
            lines.append(f"{i}. {hero} - {reason}")
        
        return "\n".join(lines)
    
    def get_role_distribution(self, suggestions):
        """
        Get role distribution of suggested bans
        Returns dict of {role: count}
        """
        from hero_data import HEROES
        
        distribution = {"Tank": 0, "Damage": 0, "Support": 0}
        
        for hero, _, _ in suggestions:
            for role, heroes in HEROES.items():
                if hero in heroes:
                    distribution[role] += 1
                    break
        
        return distribution
