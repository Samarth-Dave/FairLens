import { useMutation } from '@tanstack/react-query'
import api from '../lib/api'

export function useCreateAudit() {
  return useMutation({
    mutationFn: async (formData: FormData) => {
      const { data } = await api.post('/audits', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return data
    },
  })
}

export function useMitigate() {
  return useMutation({
    mutationFn: async ({ auditId, algorithm }: { auditId: string; algorithm: string }) => {
      const { data } = await api.post(`/audits/${auditId}/mitigate`, { algorithm })
      return data
    },
  })
}

export function useCreateReport() {
  return useMutation({
    mutationFn: async ({ auditId, standard }: { auditId: string; standard: string }) => {
      const { data } = await api.post('/reports', { auditId, standard })
      return data
    },
  })
}

export function useCreateLLMAudit() {
  return useMutation({
    mutationFn: async (template: string) => {
      const { data } = await api.post('/llm-audits', { template })
      return data
    },
  })
}
