from typing import List, Optional
from database.supabase_client import SupabaseClient

class AdminService:
    def __init__(self, supabase_client: SupabaseClient):
        self.supabase = supabase_client.get_client()
        
    async def get_industries(self) -> List[str]:
        """Get list of all available industries"""
        response = self.supabase.table("industry_prompts").select("industry").execute()
        if response.data:
            return [item["industry"] for item in response.data]
        # Return default industries if none exist
        return ["contractor", "lawyer", "therapist", "consultant", "coach", "real_estate"]
        
    async def get_industry_prompt(self, industry: str) -> Optional[str]:
        """Get system prompt for an industry"""
        response = self.supabase.table("industry_prompts").select("system_prompt").eq("industry", industry).execute()
        if response.data and len(response.data) > 0:
            return response.data[0]["system_prompt"]
        return None
        
    async def upsert_industry_prompt(self, industry: str, system_prompt: str):
        """Create or update industry system prompt"""
        # Check if industry exists
        existing = self.supabase.table("industry_prompts").select("id").eq("industry", industry).execute()
        
        data = {
            "industry": industry,
            "system_prompt": system_prompt
        }
        
        if existing.data:
            # Update existing
            self.supabase.table("industry_prompts").update(data).eq("industry", industry).execute()
        else:
            # Insert new
            self.supabase.table("industry_prompts").insert(data).execute()

