import React, { useState } from 'react';
import { patientService } from '../api/patientService';
import { useToast } from './ToastProvider';

const GENE_OPTIONS = ['CYP2D6', 'CYP2C19', 'CYP2C9', 'CYP3A4', 'DPYD'];

const GENOTYPE_OPTIONS: Record<string, string[]> = {
  CYP2D6: ['*1/*1', '*1/*2', '*2/*2', '*1/*4', '*1/*5', '*1/*10', '*4/*10', '*4/*4', '*4/*5', '*5/*5', '*1/*1xN', '*2/*2xN'],
  CYP2C19: ['*1/*1', '*1/*2', '*1/*3', '*2/*2', '*2/*3', '*3/*3', '*17/*17', '*1/*17'],
  CYP2C9: ['*1/*1', '*1/*2', '*1/*3', '*2/*2', '*2/*3', '*3/*3'],
  CYP3A4: ['*1/*1', '*1/*22', '*22/*22'],
  DPYD: ['*1/*1', '*1/*2A', '*2A/*2A'],
};

interface AddPatientModalProps {
  onClose: () => void;
  onCreated: () => void;
}

const AddPatientModal: React.FC<AddPatientModalProps> = ({ onClose, onCreated }) => {
  const { addToast } = useToast();
  const [saving, setSaving] = useState(false);
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [dob, setDob] = useState('');
  const [sex, setSex] = useState('');
  const [mrn, setMrn] = useState('');
  const [geneticProfile, setGeneticProfile] = useState<Record<string, string>>({});
  const [addGene, setAddGene] = useState('');
  const [addGenotype, setAddGenotype] = useState('');

  const availableGenes = GENE_OPTIONS.filter((g) => !(g in geneticProfile));

  const handleAddGene = () => {
    if (addGene && addGenotype) {
      setGeneticProfile((prev) => ({ ...prev, [addGene]: addGenotype }));
      setAddGene('');
      setAddGenotype('');
    }
  };

  const handleRemoveGene = (gene: string) => {
    setGeneticProfile((prev) => {
      const next = { ...prev };
      delete next[gene];
      return next;
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!firstName || !lastName || !dob || !sex || !mrn) return;

    setSaving(true);
    try {
      await patientService.create({
        first_name: firstName,
        last_name: lastName,
        date_of_birth: dob,
        sex,
        medical_record_number: mrn,
        genetic_profile: geneticProfile,
      });
      addToast('success', 'Patient created', `${firstName} ${lastName} has been added.`);
      onCreated();
      onClose();
    } catch (err: any) {
      addToast('error', 'Failed to create patient', err.response?.data?.detail || 'Something went wrong');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={() => !saving && onClose()}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '560px' }}>
        <h2>👤 Add New Patient</h2>

        <form onSubmit={handleSubmit}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div className="form-group">
              <label className="form-label" htmlFor="add-first">First Name</label>
              <input id="add-first" className="form-input" value={firstName} onChange={(e) => setFirstName(e.target.value)} required />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="add-last">Last Name</label>
              <input id="add-last" className="form-input" value={lastName} onChange={(e) => setLastName(e.target.value)} required />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
            <div className="form-group">
              <label className="form-label" htmlFor="add-dob">Date of Birth</label>
              <input id="add-dob" type="date" className="form-input" value={dob} onChange={(e) => setDob(e.target.value)} required />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="add-sex">Sex</label>
              <select id="add-sex" className="form-select" value={sex} onChange={(e) => setSex(e.target.value)} required>
                <option value="">Select...</option>
                <option value="MALE">Male</option>
                <option value="FEMALE">Female</option>
                <option value="OTHER">Other</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="add-mrn">MRN</label>
              <input id="add-mrn" className="form-input" placeholder="MRN-2024-..." value={mrn} onChange={(e) => setMrn(e.target.value)} required />
            </div>
          </div>

          {/* Genetic Profile Builder */}
          <div className="form-group">
            <label className="form-label">Genetic Profile</label>

            {Object.keys(geneticProfile).length > 0 && (
              <div className="gene-chips">
                {Object.entries(geneticProfile).map(([gene, genotype]) => (
                  <div key={gene} className="gene-chip">
                    <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>{gene}</span>
                    <span style={{ opacity: 0.7 }}>{genotype}</span>
                    <button type="button" className="gene-chip-remove" onClick={() => handleRemoveGene(gene)}>×</button>
                  </div>
                ))}
              </div>
            )}

            {availableGenes.length > 0 && (
              <div className="gene-builder-row">
                <select className="form-select" value={addGene} onChange={(e) => { setAddGene(e.target.value); setAddGenotype(''); }}>
                  <option value="">Gene...</option>
                  {availableGenes.map((g) => (
                    <option key={g} value={g}>{g}</option>
                  ))}
                </select>
                <select className="form-select" value={addGenotype} onChange={(e) => setAddGenotype(e.target.value)} disabled={!addGene}>
                  <option value="">Genotype...</option>
                  {addGene && GENOTYPE_OPTIONS[addGene]?.map((gt) => (
                    <option key={gt} value={gt}>{gt}</option>
                  ))}
                </select>
                <button type="button" className="btn btn-secondary btn-sm" onClick={handleAddGene} disabled={!addGene || !addGenotype}>
                  + Add
                </button>
              </div>
            )}

            {Object.keys(geneticProfile).length === 0 && (
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '8px' }}>
                No genes added yet. Select a gene and genotype above.
              </p>
            )}
          </div>

          <div style={{ display: 'flex', gap: '12px', marginTop: '20px' }}>
            <button type="button" className="btn btn-secondary" onClick={onClose} disabled={saving}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" style={{ flex: 1 }} disabled={saving}>
              {saving ? (
                <>
                  <span className="spinner" style={{ width: '16px', height: '16px', borderWidth: '2px' }} />
                  Saving...
                </>
              ) : 'Create Patient'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AddPatientModal;
