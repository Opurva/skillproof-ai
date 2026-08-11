export interface GitHubConnection {
  id: string;
  github_user_id: number;
  github_username: string;
  display_name: string | null;
  bio: string | null;
  avatar_url: string | null;
  profile_url: string;
  public_repos: number;
  followers: number;
  following: number;
  last_synced_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface GitHubConnectionStatus {
  connected: boolean;
  connection: GitHubConnection | null;
}

export interface GitHubRepository {
  id: string;
  github_repo_id: number;

  name: string;
  full_name: string;
  description: string | null;

  html_url: string;
  homepage: string | null;

  primary_language: string | null;

  stars_count: number;
  forks_count: number;
  watchers_count: number;
  open_issues_count: number;

  is_fork: boolean;
  is_archived: boolean;

  topics: string[];

  default_branch: string | null;

  github_created_at: string | null;
  github_updated_at: string | null;
  pushed_at: string | null;

  synced_at: string;
}

export interface GitHubSyncResponse {
  connection: GitHubConnection;
  repositories_synced: number;
}