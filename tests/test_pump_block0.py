import base64,json,struct
from pathlib import Path
from sol_parser.dex_parsers import parse_trade_from_data
from sol_parser.pump_upgrade import parse_pump_upgrade_event
from sol_parser.grpc_types import EventMetadata

def test_real_trade_and_synthetic_fee_tail():
    fixture=json.loads((Path(__file__).parent/'fixtures/pump_block0_event.json').read_text())
    raw=base64.b64decode(fixture['trade_event_base64'])[8:]
    real=parse_trade_from_data(raw,{},False).data
    assert real.fee==1840743 and real.block0_fee==0
    for size in (0,8,16,24):
        data=raw[:-24]+struct.pack('<3Q',11,22,33)[:size]
        event=parse_trade_from_data(data,{},False).data
        assert (event.creator_fee_unclaimed,event.quote_transfer_fee,event.block0_fee)==(11 if size>=8 else 0,22 if size>=16 else 0,33 if size>=24 else 0)
        assert event.fee==real.fee
    assert parse_trade_from_data(raw[:-1],{},False).data is None

def test_postcomplete_block0_tail():
    for size in (224,232):
        data=bytes(224)+struct.pack('<Q',33)
        event=parse_pump_upgrade_event(18146529233607700591,data[:size],EventMetadata()).data
        assert event.block0_fee==(33 if size==232 else 0)
