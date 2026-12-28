DELETE FROM sessions WHERE seen_at < now() - interval '7 days';
