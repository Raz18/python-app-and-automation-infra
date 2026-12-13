# Admin and Analyst are separate duties

Admin is not a super-user. Admins manage Users and Log Sources; Analysts create Log Events, work Incidents and start Synchronizations; neither can do the other's job. We chose this over "Admin can do everything" because separation of duties is how security tooling is really run, and it gives a genuine three-role permission matrix to enforce and test.
