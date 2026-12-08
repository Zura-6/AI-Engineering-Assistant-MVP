import { useCallback, useEffect, useState } from "react";
import { fetchAIHealth, fetchHealth } from "../services/apiClient";
import type { AIHealthStatus, HealthStatus } from "../types/api";

export function useHealth() {
  const [backendHealth, setBackendHealth] = useState<HealthStatus | null>(null);
  const [aiHealth, setAiHealth] = useState<AIHealthStatus | null>(null);
  const [isChecking, setIsChecking] = useState(false);

  const refreshHealth = useCallback(async () => {
    setIsChecking(true);
    try {
      const [h, ai] = await Promise.all([fetchHealth(), fetchAIHealth()]);
      setBackendHealth(h);
      setAiHealth(ai);
    } catch {
      setBackendHealth(null);
      setAiHealth(null);
    } finally {
      setIsChecking(false);
    }
  }, []);

  useEffect(() => {
    void refreshHealth();
  }, [refreshHealth]);

  return { backendHealth, aiHealth, isChecking, refreshHealth };
}

