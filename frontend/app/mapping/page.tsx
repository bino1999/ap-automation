'use client';

import { useState, useEffect } from 'react';
import { Layout, DataTable, Card, Button } from '@components';
import { ApiClient } from '@services/api';
import { Vendor, Account } from '@/types';
import toast from 'react-hot-toast';

// Local UI types that map from API types
interface VendorUI {
  id: number;
  name: string;
  code: string;
  type: string;
}

interface AccountUI {
  id: number;
  code: string;
  name: string;
  description: string;
}

export default function MappingPage() {
  const [tab, setTab] = useState<'vendors' | 'accounts' | 'rules'>('vendors');
  const [vendors, setVendors] = useState<VendorUI[]>([]);
  const [accounts, setAccounts] = useState<AccountUI[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState<any>({});

  useEffect(() => {
    fetchData();
  }, [tab]);

  const fetchData = async () => {
    try {
      const api = ApiClient.getInstance();
      setLoading(true);

      if (tab === 'vendors') {
        const apiVendors = await api.getVendors();
        const mappedVendors: VendorUI[] = (apiVendors ?? []).map((v) => ({
          id: v.id,
          name: v.vendor_name,
          code: v.vendor_code,
          type: v.creditor_type || 'TRADE',
        }));
        setVendors(mappedVendors);
      } else if (tab === 'accounts') {
        const apiAccounts = await api.getAccounts();
        const mappedAccounts: AccountUI[] = (apiAccounts ?? []).map((a) => ({
          id: a.id,
          code: a.account_code,
          name: a.account_description,
          description: a.account_type,
        }));
        setAccounts(mappedAccounts);
      }
    } catch (error) {
      toast.error('Failed to load data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleAddVendor = async () => {
    try {
      const api = ApiClient.getInstance();
      await api.createVendor({
        vendor_name: formData.name,
        vendor_code: formData.vendor_code,
        creditor_type: formData.creditor_type as 'TRADE' | 'OTHERS',
      });
      toast.success('Vendor added successfully!');
      setFormData({});
      setShowForm(false);
      fetchData();
    } catch (error) {
      toast.error('Failed to add vendor');
      console.error(error);
    }
  };

  const handleAddAccount = async () => {
    try {
      const api = ApiClient.getInstance();
      await api.createAccount({
        account_code: formData.account_code,
        account_description: formData.account_name,
        account_type: formData.description,
      });
      toast.success('Account added successfully!');
      setFormData({});
      setShowForm(false);
      fetchData();
    } catch (error) {
      toast.error('Failed to add account');
      console.error(error);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Mapping Management</h1>
          <p className="text-gray-600 mt-2">Configure vendors, accounts, and matching rules</p>
        </div>

        {/* Tabs */}
        <div className="flex gap-2 border-b">
          {['vendors', 'accounts', 'rules'].map((t) => (
            <button
              key={t}
              onClick={() => setTab(t as any)}
              className={`px-4 py-2 font-medium transition-colors ${
                tab === t
                  ? 'border-b-2 border-blue-500 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </button>
          ))}
        </div>

        {/* Vendors Tab */}
        {tab === 'vendors' && (
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold">Vendor Master</h2>
              <Button
                variant="primary"
                onClick={() => setShowForm(!showForm)}
              >
                {showForm ? '✕ Close' : '+ Add Vendor'}
              </Button>
            </div>

            {showForm && (
              <Card title="Add New Vendor">
                <div className="space-y-4">
                  <input
                    type="text"
                    placeholder="Vendor Name"
                    value={formData.name || ''}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                  <input
                    type="text"
                    placeholder="Vendor Code"
                    value={formData.vendor_code || ''}
                    onChange={(e) => setFormData({ ...formData, vendor_code: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                  <select
                    value={formData.creditor_type || ''}
                    onChange={(e) => setFormData({ ...formData, creditor_type: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                  >
                    <option value="">Select Type</option>
                    <option value="VENDOR">Vendor</option>
                    <option value="SUPPLIER">Supplier</option>
                  </select>
                  <div className="flex gap-2">
                    <Button variant="primary" onClick={handleAddVendor}>
                      Save Vendor
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={() => {
                        setShowForm(false);
                        setFormData({});
                      }}
                    >
                      Cancel
                    </Button>
                  </div>
                </div>
              </Card>
            )}

            <Card>
              <div className="space-y-2">
                {vendors.length === 0 ? (
                  <p className="text-gray-500 text-center py-8">No vendors configured</p>
                ) : (
                  vendors.map((vendor) => (
                    <div key={vendor.id} className="flex justify-between items-center p-3 border rounded-lg">
                      <div>
                        <p className="font-medium">{vendor.name}</p>
                        <p className="text-sm text-gray-600">{vendor.code}</p>
                      </div>
                      <span className="text-sm bg-blue-100 text-blue-800 px-3 py-1 rounded-full">
                        {vendor.type}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        )}

        {/* Accounts Tab */}
        {tab === 'accounts' && (
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold">Account Master</h2>
              <Button
                variant="primary"
                onClick={() => setShowForm(!showForm)}
              >
                {showForm ? '✕ Close' : '+ Add Account'}
              </Button>
            </div>

            {showForm && (
              <Card title="Add New Account">
                <div className="space-y-4">
                  <input
                    type="text"
                    placeholder="Account Code"
                    value={formData.account_code || ''}
                    onChange={(e) => setFormData({ ...formData, account_code: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                  <input
                    type="text"
                    placeholder="Account Name"
                    value={formData.account_name || ''}
                    onChange={(e) => setFormData({ ...formData, account_name: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                  <textarea
                    placeholder="Description"
                    value={formData.description || ''}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    className="w-full px-3 py-2 border rounded-lg"
                    rows={3}
                  />
                  <div className="flex gap-2">
                    <Button variant="primary" onClick={handleAddAccount}>
                      Save Account
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={() => {
                        setShowForm(false);
                        setFormData({});
                      }}
                    >
                      Cancel
                    </Button>
                  </div>
                </div>
              </Card>
            )}

            <Card>
              <div className="space-y-2">
                {accounts.length === 0 ? (
                  <p className="text-gray-500 text-center py-8">No accounts configured</p>
                ) : (
                  accounts.map((account) => (
                    <div key={account.id} className="p-3 border rounded-lg">
                      <p className="font-medium">{account.code} - {account.name}</p>
                      <p className="text-sm text-gray-600">{account.description}</p>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        )}

        {/* Rules Tab */}
        {tab === 'rules' && (
          <Card>
            <div className="text-center py-8 text-gray-500">
              <p>Keywords matching rules are configured via the API</p>
              <p className="text-sm mt-2">See documentation for details</p>
            </div>
          </Card>
        )}
      </div>
    </Layout>
  );
}
