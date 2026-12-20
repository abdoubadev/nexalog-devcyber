REVOKE CONNECT,TEMPORARY ON DATABASE nexatrack FROM PUBLIC;
GRANT CONNECT ON DATABASE nexatrack TO nexatrack_app;
GRANT USAGE ON SCHEMA public TO nexatrack_app;
GRANT SELECT ON TABLE public.app_users TO nexatrack_app;
GRANT SELECT,INSERT,UPDATE ON TABLE public.shipments TO nexatrack_app;
GRANT SELECT,USAGE ON SEQUENCE public.shipments_id_seq TO nexatrack_app;
