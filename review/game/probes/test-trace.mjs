// Run only in an isolated temporary directory alongside the reviewed parser and test trace.
import {parseTraceEventsFromBuffer as parse} from './extracts/trace.ts';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const buf=readFileSync('events.json');
const {events}=parse(buf,{eventsPerBatch:13});
assert.deepEqual(events,JSON.parse(buf.toString()).traceEvents);
assert.throws(()=>parse(Buffer.from('{"traceEvents":[{"name":"open"}')),SyntaxError);
console.log(JSON.stringify({events:events.length,comparedAllFields:true,eventsPerBatch:13,rejectedTruncation:true}));
