SELECT id FROM invoices
WHERE paid_at IS NULL
  AND due_at < now() - interval '7 days';
