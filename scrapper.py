import requests
import json
from datetime import datetime
from collections import defaultdict


def get_commits_page(after_cursor, page_num):
    """Fetch a page of commits from GitHub"""
    url = "https://github.com/AutoKlav/next_frontend/commits/main"

    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    params = {
        "after": after_cursor,
        "page": page_num
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None


def extract_commit_counts(data):
    """Extract commit counts from GitHub response"""
    commit_counts = defaultdict(int)

    if not data or 'payload' not in data:
        return commit_counts

    payload = data['payload']

    # Extract from commitGroups
    if 'commitGroups' in payload:
        for group in payload['commitGroups']:
            date_str = group.get('title', '')
            commit_count = len(group.get('commits', []))
            if date_str and commit_count > 0:
                commit_counts[date_str] += commit_count

    # Also check for commits in other parts of the payload
    if 'commits' in payload:
        commit_count = len(payload['commits'])
        if commit_count > 0:
            # Use current date as fallback if no specific date found
            current_date = datetime.now().strftime("%B %d, %Y")
            commit_counts[current_date] += commit_count

    return commit_counts


def main():
    base_after = "2103e858bbca4f60a3e26591d11c6934562d4cdd+"
    commit_totals = defaultdict(int)

    print("Fetching commit data from GitHub...")
    print("=" * 50)

    for i in range(20):
        after_cursor = f"{base_after}{i * 35}"  # 0, 35, 70, etc.
        page_num = i + 1

        #print(f"\n📄 PAGE {page_num} (after: {after_cursor})")
        #print("-" * 30)

        data = get_commits_page(after_cursor, page_num)

        if not data:
            print(f"❌ Failed to fetch page {page_num}")
            continue

        page_counts = extract_commit_counts(data)

        # Display commit counts for this page in the requested format
        if page_counts:
            for date_str, count in page_counts.items():
                print(f"{date_str} : {count}")
                commit_totals[date_str] += count
            #print(f"📊 Page total: {sum(page_counts.values())} commits")
        else:
            print("ℹ️  No commits found on this page")

        # Add small delay to be respectful to GitHub's servers
        import time
        time.sleep(1)

    print("\n" + "=" * 50)
    print("📈 COMMIT SUMMARY (TOTAL):")
    print("=" * 50)

    # Convert to list and sort by date
    sorted_dates = sorted(
        commit_totals.items(),
        key=lambda x: datetime.strptime(x[0], "%B %d, %Y"),
        reverse=True
    )

    total_commits = 0
    for date_str, count in sorted_dates:
        print(f"{date_str} : {count}")
        total_commits += count

    #print("-" * 30)
    #print(f"📦 TOTAL COMMITS: {total_commits}")
    #print(f"📅 UNIQUE DATES: {len(sorted_dates)}")


if __name__ == "__main__":
    main()
