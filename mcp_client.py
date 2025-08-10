import requests
import json

def main():
    base_url = "http://localhost:8000"
    
    try:
        # Check if server is running
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Server is running and healthy")
        else:
            print("❌ Server health check failed")
            return
            
        # List available tools
        response = requests.get(f"{base_url}/tools")
        if response.status_code == 200:
            tools = response.json()
            print("\n📋 Available tools:")
            for tool in tools["tools"]:
                print(f"  - {tool['name']}: {tool['description']}")
        
        # Call the get_top_headlines tool
        print(f"\n🔍 Fetching news headlines for 'artificial intelligence'...")
        response = requests.post(
            f"{base_url}/get_top_headlines",
            json={"topic": "artificial intelligence", "page_size": 5}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📰 News headlines for '{result['topic']}' (Total: {result['total_results']}):")
            for i, headline in enumerate(result["content"], 1):
                print(f"  {i}. {headline}")
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()