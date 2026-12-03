# Evidence — 12_Application (Streamlit)
- pytest_app_pages.log — AppTest read-only: every page + entrypoint render without exception, synthetic banner present,
  write buttons disabled until confirmation, no free-text SQL input.
- streamlit_smoke.log — headless `streamlit run` on 127.0.0.1:8599 (HTTP 200 + /_stcore/health ok), stopped afterwards.
- screenshots/*.png — genuine headless Chrome (DevTools Protocol) captures of the running app on synthetic data.
- SQL catalog check (manual AppTest run, read-only): 13/14 catalog queries executed as msig_analyst with EXPLAIN;
  07_sensitive_exposure_wrong correctly DENIED ("permission denied for table dim_customer").
- Write actions (simulator, pipeline run, review decisions) were IMPLEMENTED but NOT EXECUTED during testing
  (main thread was running scenarios concurrently).
