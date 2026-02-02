"use client";

import DefaultLayout from "@/components/Layouts/DefaultLayout";
import Card from "@/components/Card";
import Table from "@/components/Table";
import Button from "@/components/Button";
import Input from "@/components/Input";
import Select from "@/components/Select";
import { useEffect, useState } from "react";
import type { CityQueueList } from "@/types/cityQueue";

export default function CitiesPage() {
  const [data, setData] = useState<CityQueueList | null>(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");

  const fetchCities = (pageOverride?: number) => {
    setLoading(true);
    const p = pageOverride ?? page;
    const base = process.env.NEXT_PUBLIC_BASE_API_URL || "";
    const params = new URLSearchParams({
      page: String(p),
      page_size: String(pageSize),
    });
    if (search) params.set("search", search);
    if (status) params.set("status", status);

    fetch(`${base}/api/v1/cities/queue?${params}`)
      .then((res) => res.json())
      .then((d: CityQueueList) => {
        setData(d);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  };

  useEffect(() => {
    fetchCities();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, status]);

  const onSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      setPage(1);
      fetchCities(1);
    }
  };

  const handleSearchClick = () => {
    setPage(1);
    fetchCities(1);
  };

  const runDiscovery = (cityId?: string) => {
    const base = process.env.NEXT_PUBLIC_BASE_API_URL || "";
    const msg = cityId ? "Start discovery for this city?" : "Start discovery for the next pending city?";
    if (!confirm(msg)) return;

    const url = new URL(`${base}/api/v1/jobs/discovery`);
    if (cityId) url.searchParams.set("city_id", cityId);

    fetch(url.toString(), { method: "POST" })
      .then((res) => {
        if (res.ok) {
          alert("Discovery job started!");
          // Auto refresh after a short delay to likely see "IN_PROGRESS"
          setTimeout(fetchCities, 500);
        }
        else alert("Failed to start discovery.");
      })
      .catch((err) => alert("Error: " + err));
  };

  const columns = [
    { key: "city_name", label: "City" },
    { key: "state", label: "State" },
    { key: "status", label: "Status" },
    { key: "last_searched_at", label: "Last searched", render: (val: string | number | null) => val ? new Date(val).toLocaleDateString() : "—" },
    { key: "organizations_found", label: "Orgs found" },
    {
      key: "actions",
      label: "Actions",
      render: (_: unknown, row: { id: string }) => (
        <div onClick={(e) => e.stopPropagation()}>
          <Button variant="outline" size="sm" onClick={() => runDiscovery(row.id)}>
            Run
          </Button>
        </div>
      )
    }
  ];

  const statusOptions = [
    { value: "", label: "All Statuses" },
    { value: "PENDING", label: "Pending" },
    { value: "IN_PROGRESS", label: "In Progress" },
    { value: "COMPLETED", label: "Completed" },
    { value: "FAILED", label: "Failed" },
  ];

  return (
    <DefaultLayout>
      <Card>
        <div className="flex flex-col gap-4 mb-6">
          <div className="flex justify-between items-center">
            <h1 className="text-2xl font-bold">Geo-Queue</h1>
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => fetchCities()}>
                Refresh
              </Button>
              <Button
                variant="primary"
                onClick={() => runDiscovery()}
              >
                Run Next Pending
              </Button>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-4">
            <div className="w-full sm:w-1/3">
              <Input
                placeholder="Search city..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={onSearchKeyDown}
              />
            </div>
            <div className="w-full sm:w-1/3">
              <Select
                options={statusOptions}
                value={status}
                onChange={(e) => {
                  setStatus(e.target.value);
                  setPage(1);
                }}
              />
            </div>
            <div className="w-full sm:w-auto">
              <Button variant="primary" onClick={handleSearchClick} className="mt-0.5" >Search</Button>
            </div>
          </div>
        </div>

        <p className="mb-4 text-gray-600 dark:text-gray-400">
          Discovery status by city. Server-side search & filter.
        </p>

        <Table
          columns={columns}
          dataSource={data?.items ?? []}
          loading={loading}
          pagination={
            data
              ? {
                current: page,
                pageSize: pageSize,
                total: data.total,
                onChange: setPage,
              }
              : undefined
          }
        />
      </Card>
    </DefaultLayout>
  );
}
