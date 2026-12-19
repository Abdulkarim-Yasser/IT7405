// Run with: mongosh --file mongodb_commands.js
db = db.getSiblingDB("qualitygate_db");

print("--- RESET SAMPLE DATA ---");
db.inspections_batch.deleteMany({});
db.inspections_product.deleteMany({});
// drop last run's index so the first explain runs without one
try { db.inspections_batch.dropIndex("by_status"); } catch (e) {}

print("--- CREATE ---");
db.inspections_product.insertOne({
  name: "A4 Spiral Notebook",
  notebook_size: "A4",
  pages: 100
});

db.inspections_product.insertMany([
  { name: "A5 Lecture Notebook", notebook_size: "A5", pages: 80 },
  { name: "B5 Workbook", notebook_size: "B5", pages: 60 }
]);

const a4 = db.inspections_product.findOne({ name: "A4 Spiral Notebook" })._id;
const a5 = db.inspections_product.findOne({ name: "A5 Lecture Notebook" })._id;
const b5 = db.inspections_product.findOne({ name: "B5 Workbook" })._id;

db.inspections_batch.insertOne({
  batch_code: "NB-001",
  product_id: a4,
  customer: "Bahrain Polytechnic",
  quantity: 200,
  details: { production_line: "Line A", production_date: ISODate("2026-12-01") },
  inspections: [],
  status: "Pending Inspection"
});

db.inspections_batch.insertMany([
  {
    batch_code: "NB-002",
    product_id: a5,
    customer: "Pearl Hotel",
    quantity: 150,
    details: { production_line: "Line B", production_date: ISODate("2026-12-02") },
    inspections: [
      {
        round_number: 1, inspected_on: ISODate("2026-12-03"),
        correct_cover: true, readable_print: true, pages_ok: true,
        pages_in_order: true, binding_ok: false, no_loose_cuttings: true,
        decision: "Rework Required"
      }
    ],
    status: "Rework Required"
  },
  {
    batch_code: "NB-003",
    product_id: b5,
    customer: "Al Noor School",
    quantity: 300,
    details: { production_line: "Line A", production_date: ISODate("2026-12-03") },
    inspections: [
      {
        round_number: 1, inspected_on: ISODate("2026-12-04"),
        correct_cover: false, readable_print: true, pages_ok: true,
        pages_in_order: true, binding_ok: true, no_loose_cuttings: true,
        decision: "Rejected"
      }
    ],
    status: "Rejected"
  }
]);

// more batches so the explain results are worth reading
const customers = ["Bahrain Polytechnic", "Pearl Hotel", "Al Noor School", "Manama Training Centre", "Kanoo School", "Aliman School"];
const products = [a4, a5, b5];
const statuses = ["Pending Inspection", "Rework Required", "Approved", "Released", "Rejected"];
function inspection(decision, day) {
  const r = {
    round_number: 1, inspected_on: ISODate("2026-12-" + day),
    correct_cover: true, readable_print: true, pages_ok: true,
    pages_in_order: true, binding_ok: true, no_loose_cuttings: true,
    decision: decision
  };
  if (decision === "Rework Required") r.binding_ok = false;
  if (decision === "Rejected") r.pages_ok = false;
  return r;
}
for (let i = 4; i <= 20; i++) {
  const status = statuses[i % 5];
  const day = String(5 + (i % 10)).padStart(2, "0");
  db.inspections_batch.insertOne({
    batch_code: "NB-" + String(i).padStart(3, "0"),
    product_id: products[i % 3],
    customer: customers[i % 6],
    quantity: 50 * (1 + (i % 6)),
    details: { production_line: i % 2 === 0 ? "Line A" : "Line B", production_date: ISODate("2026-12-" + day) },
    inspections: status === "Pending Inspection" ? [] : [inspection(status, day)],
    status: status
  });
}
print("batches:", db.inspections_batch.countDocuments());

print("--- READ ---");
printjson(db.inspections_batch.findOne({ batch_code: "NB-001" }));
printjson(db.inspections_batch.find({ status: "Approved" }).toArray());
printjson(
  db.inspections_batch.find(
    { customer: "Bahrain Polytechnic", status: "Released" },
    { batch_code: 1, quantity: 1, status: 1, _id: 0 }
  ).toArray()
);
printjson(db.inspections_batch.find({ quantity: { $gte: 250 } }, { batch_code: 1, quantity: 1, _id: 0 }).toArray());
printjson(db.inspections_batch.find({ "details.production_line": "Line B" }, { batch_code: 1, _id: 0 }).toArray());
printjson(db.inspections_batch.find({ "inspections.decision": "Rejected" }, { batch_code: 1, _id: 0 }).toArray());

print("--- UPDATE ---");
// single document
printjson(db.inspections_batch.updateOne({ batch_code: "NB-001" }, { $set: { quantity: 250 } }));
// add an inspection round to the array
printjson(db.inspections_batch.updateOne(
  { batch_code: "NB-002" },
  {
    $push: {
      inspections: {
        round_number: 2, inspected_on: ISODate("2026-12-10"),
        correct_cover: true, readable_print: true, pages_ok: true,
        pages_in_order: true, binding_ok: true, no_loose_cuttings: true,
        decision: "Approved"
      }
    },
    $set: { status: "Approved" }
  }
));
// many documents
printjson(db.inspections_batch.updateMany(
  { customer: "Pearl Hotel" },
  { $set: { customer: "Pearl Hotel Group" } }
));

// replace a whole document
printjson(db.inspections_batch.replaceOne(
  { batch_code: "NB-003" },
  {
    batch_code: "NB-003",
    product_id: b5,
    customer: "Al Noor School",
    quantity: 300,
    details: { production_line: "Line B", production_date: ISODate("2026-12-03") },
    inspections: [],
    status: "Pending Inspection"
  }
));
printjson(db.inspections_batch.findOne({ batch_code: "NB-003" }));

print("--- DELETE ---");
printjson(db.inspections_batch.deleteOne({ batch_code: "NB-020" }));
printjson(db.inspections_batch.deleteMany({ status: "Rejected", quantity: { $lt: 200 } }));
print("batches left:", db.inspections_batch.countDocuments());

print("--- EXPLAIN WITHOUT INDEX ---");
printjson(db.inspections_batch.find({ status: "Approved" }).explain("executionStats"));

print("--- CREATE INDEX ---");
printjson(db.inspections_batch.createIndex({ status: 1 }, { name: "by_status" }));
printjson(db.inspections_batch.getIndexes());

print("--- EXPLAIN WITH INDEX ---");
printjson(db.inspections_batch.find({ status: "Approved" }).explain("executionStats"));

print("--- EXPLAIN PRODUCT LOOKUP ---");
printjson(db.inspections_batch.find({ product_id: a4 }).explain("executionStats"));
