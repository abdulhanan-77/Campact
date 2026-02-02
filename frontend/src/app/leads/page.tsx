"use client";

import DefaultLayout from "@/components/Layouts/DefaultLayout";
import Card from "@/components/Card";
import Button from "@/components/Button";
import Table from "@/components/Table";
import Modal from "@/components/Modal";
import Input from "@/components/Input";
import { useEffect, useState } from "react";
import type { OrganizationList, OrganizationDetail } from "@/types/organization";

const BASE = process.env.NEXT_PUBLIC_BASE_API_URL || "";

export default function LeadsPage() {
  const [list, setList] = useState<OrganizationList | null>(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [detail, setDetail] = useState<OrganizationDetail | null>(null);
  const [suppressModal, setSuppressModal] = useState(false);
  const [suppressOrgId, setSuppressOrgId] = useState<string | null>(null);
  const [suppressNotes, setSuppressNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Add Lead State
  const [addModal, setAddModal] = useState(false);
  const [newName, setNewName] = useState("");
  const [newDomain, setNewDomain] = useState("");

  const fetchList = (pageOverride?: number) => {
    setLoading(true);
    const p = pageOverride ?? page;
    const params = new URLSearchParams({ page: String(p), page_size: "10" });
    if (search) params.set("search", search);
    fetch(`${BASE}/api/v1/organizations?${params}`)
      .then((res) => res.json())
      .then((d: OrganizationList) => {
        setList(d);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  };

  useEffect(() => {
    fetchList();
  }, [page]);

  const onSearchClick = () => {
    setPage(1);
    fetchList(1);
  };

  const openDetail = (id: string) => {
    fetch(`${BASE}/api/v1/organizations/${id}`)
      .then((res) => res.json())
      .then((d: OrganizationDetail) => setDetail(d));
  };

  const openSuppress = (orgId: string) => {
    setSuppressOrgId(orgId);
    setSuppressNotes("");
    setSuppressModal(true);
  };

  const submitSuppress = () => {
    if (!suppressOrgId) return;
    setSubmitting(true);
    fetch(`${BASE}/api/v1/suppression/manual`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        org_id: suppressOrgId,
        reason: "MANUAL_SUPPRESSION",
        notes: suppressNotes,
      }),
    })
      .then((res) => {
        if (res.ok) {
          setSuppressModal(false);
          setSuppressOrgId(null);
          fetchList();
          if (detail?.id === suppressOrgId) setDetail(null);
        }
        setSubmitting(false);
      })
      .catch(() => setSubmitting(false));

  };

  const submitAdd = () => {
    if (!newName) return alert("Name is required");
    setSubmitting(true);
    fetch(`${BASE}/api/v1/organizations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: newName, domain: newDomain }),
    })
      .then(async (res) => {
        if (res.ok) {
          setAddModal(false);
          setNewName("");
          setNewDomain("");
          fetchList();
        } else {
          alert("Failed to create lead");
        }
        setSubmitting(false);
      })
      .catch((e) => {
        alert("Error: " + e);
        setSubmitting(false);
      });
  };

  const deleteOrg = (id: string) => {
    if (!confirm("Are you sure you want to delete this lead?")) return;
    fetch(`${BASE}/api/v1/organizations/${id}`, { method: "DELETE" })
      .then((res) => {
        if (res.ok) fetchList();
        else alert("Failed to delete");
      });
  };

  const emailOrg = (id: string, name: string) => {
    if (!confirm(`Send Instantly email to ${name}?`)) return;
    fetch(`${BASE}/api/v1/jobs/email-lead/${id}`, { method: "POST" })
      .then((res) => {
        if (res.ok) alert("Email queued!");
        else alert("Failed to queue email");
      });
  };

  const columns = [
    { key: "name", label: "Name" },
    { key: "domain", label: "Domain" },
    { key: "city", label: "City" },
    { key: "org_type", label: "Type" },
    { key: "alignment_decision", label: "Alignment" },
    { key: "priority_score", label: "Score" },
    { key: "status", label: "Status" },
    {
      key: "actions",
      label: "Actions",
      render: (_: unknown, row: { id: string; name: string }) => (
        <div onClick={(e) => e.stopPropagation()} className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => emailOrg(row.id, row.name)}
            className="text-blue-600 border-blue-600 hover:bg-blue-50"
          >
            Email
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => openSuppress(row.id)}
          >
            Suppress
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => deleteOrg(row.id)}
            className="text-red-600 border-red-600 hover:bg-red-50"
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <DefaultLayout>
      <Card>
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold">Lead review</h1>
          <div className="flex gap-2">
            <Input
              type="text"
              placeholder="Search name, domain, city"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && onSearchClick()}
            />
            <Button variant="primary" onClick={onSearchClick}>
              Search
            </Button>
            <Button
              variant="primary"
              onClick={() => setAddModal(true)}
              className="bg-green-600 hover:bg-green-700 ml-2"
            >
              Add Lead
            </Button>
          </div>
        </div>
        <Table
          columns={columns}
          dataSource={(list?.items ?? []).map((item) => ({ ...item, name: item.name ?? "" }))}
          loading={loading}
          onRowClick={(row) => openDetail((row as { id: string }).id)}
          pagination={
            list
              ? {
                current: page,
                pageSize: 10,
                total: list.total,
                onChange: setPage,
              }
              : undefined
          }
        />
        {detail && (
          <Modal
            isOpen={!!detail}
            onCancle={() => setDetail(null)}
            title={detail.name ?? "Organization detail"}
            size="lg"
          >
            <div className="space-y-2 text-sm">
              <p><strong>Domain:</strong> {detail.domain ?? "—"}</p>
              <p><strong>City:</strong> {detail.city ?? "—"}</p>
              <p><strong>Alignment:</strong> {detail.alignment_decision ?? "—"}</p>
              <p><strong>Evidence:</strong> {detail.alignment_evidence ?? "—"}</p>
              <p><strong>Personalization:</strong> {detail.personalization_angle ?? "—"}</p>
              {detail.website_intelligence && (
                <pre className="mt-2 p-2 bg-gray-100 dark:bg-gray-800 rounded text-xs overflow-auto max-h-40">
                  {JSON.stringify(detail.website_intelligence, null, 2)}
                </pre>
              )}
            </div>
            <div className="mt-4 flex justify-end gap-2">
              <Button variant="outline" onClick={() => setDetail(null)}>Close</Button>
              <Button variant="primary" onClick={() => detail.id && openSuppress(detail.id)} aria-label="Suppress this organization">
                Manual Suppression
              </Button>
            </div>
          </Modal>
        )}
        <Modal
          isOpen={suppressModal}
          onCancle={() => setSuppressModal(false)}
          title="Manual suppression"
        >
          <label className="block mb-2 font-medium">Notes (optional)</label>
          <Input
            type="text"
            value={suppressNotes}
            onChange={(e) => setSuppressNotes(e.target.value)}
            placeholder="Reason or notes"
          />
          <div className="mt-4 flex justify-end gap-2">
            <Button variant="outline" onClick={() => setSuppressModal(false)}>Cancel</Button>
            <Button variant="primary" onClick={submitSuppress} disabled={submitting}>
              {submitting ? "Saving…" : "Suppress"}
            </Button>
          </div>
        </Modal>

        {/* ADD MODAL */}
        <Modal
          isOpen={addModal}
          onCancle={() => setAddModal(false)}
          title="Add Manual Lead"
        >
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium">Organization Name *</label>
              <Input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="e.g. Grace Church" />
            </div>
            <div>
              <label className="block text-sm font-medium">Domain</label>
              <Input value={newDomain} onChange={(e) => setNewDomain(e.target.value)} placeholder="e.g. grace.org" />
            </div>
            <div className="flex justify-end gap-2 mt-4">
              <Button variant="outline" onClick={() => setAddModal(false)}>Cancel</Button>
              <Button variant="primary" onClick={submitAdd} disabled={submitting}>
                {submitting ? "Saving..." : "Create Lead"}
              </Button>
            </div>
          </div>
        </Modal>
      </Card>
    </DefaultLayout>
  );
}
