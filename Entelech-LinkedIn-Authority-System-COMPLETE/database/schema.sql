-- Entelech LinkedIn Authority System Database Schema
-- SQLite/PostgreSQL compatible schema for lead management and system tracking

-- Enable foreign key constraints (SQLite)
PRAGMA foreign_keys = ON;

-- Prospects table - Core lead management
CREATE TABLE IF NOT EXISTS prospects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    linkedin_id TEXT UNIQUE NOT NULL,
    first_name TEXT,
    last_name TEXT,
    job_title TEXT,
    company_name TEXT,
    industry TEXT,
    location TEXT,
    email TEXT,
    phone TEXT,
    
    -- Lead scoring and qualification
    lead_score INTEGER DEFAULT 0 CHECK (lead_score >= 0 AND lead_score <= 100),
    qualification_stage TEXT DEFAULT 'unqualified' CHECK (qualification_stage IN ('unqualified', 'low_priority', 'qualified', 'high_priority', 'disqualified')),
    
    -- Connection and engagement tracking
    connection_status TEXT DEFAULT 'pending' CHECK (connection_status IN ('pending', 'accepted', 'declined', 'withdrawn')),
    connection_date TIMESTAMP,
    first_interaction TIMESTAMP,
    last_interaction TIMESTAMP,
    
    -- Engagement metrics
    total_interactions INTEGER DEFAULT 0,
    post_engagements INTEGER DEFAULT 0,
    messages_exchanged INTEGER DEFAULT 0,
    profile_views INTEGER DEFAULT 0,
    
    -- Lead source and attribution
    lead_source TEXT DEFAULT 'linkedin_organic',
    source_post_id TEXT,
    source_campaign TEXT,
    
    -- Notes and additional data
    notes TEXT,
    custom_fields JSON,
    
    -- Audit and timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_contacted TIMESTAMP
);

-- Content performance tracking
CREATE TABLE IF NOT EXISTS content_performance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id TEXT UNIQUE NOT NULL,
    post_type TEXT NOT NULL,
    content_theme TEXT,
    content_week_theme TEXT,
    
    -- Post metadata
    published_at TIMESTAMP NOT NULL,
    post_content TEXT,
    hashtags TEXT,
    
    -- Engagement metrics
    views INTEGER DEFAULT 0,
    reactions INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    clicks INTEGER DEFAULT 0,
    
    -- Performance calculations
    engagement_rate REAL DEFAULT 0.0,
    reach_rate REAL DEFAULT 0.0,
    
    -- Lead generation attribution
    leads_generated INTEGER DEFAULT 0,
    connections_generated INTEGER DEFAULT 0,
    meetings_attributed INTEGER DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Message sequences and DM tracking
CREATE TABLE IF NOT EXISTS message_sequences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prospect_id INTEGER NOT NULL,
    sequence_type TEXT DEFAULT 'connection_follow_up',
    sequence_step INTEGER NOT NULL CHECK (sequence_step > 0),
    
    -- Message details
    message_content TEXT NOT NULL,
    message_type TEXT CHECK (message_type IN ('connection_request', 'thank_you', 'value_share', 'audit_offer', 'social_proof', 'final_cta')),
    
    -- Timing and scheduling
    scheduled_for TIMESTAMP,
    sent_at TIMESTAMP,
    
    -- Response tracking
    response_received BOOLEAN DEFAULT FALSE,
    response_timestamp TIMESTAMP,
    response_content TEXT,
    response_sentiment TEXT CHECK (response_sentiment IN ('positive', 'neutral', 'negative')),
    
    -- Next steps
    next_step_due TIMESTAMP,
    sequence_status TEXT DEFAULT 'active' CHECK (sequence_status IN ('active', 'paused', 'completed', 'cancelled')),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prospect_id) REFERENCES prospects(id)
);

-- Daily system metrics and performance tracking
CREATE TABLE IF NOT EXISTS system_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE UNIQUE NOT NULL,
    
    -- Activity metrics
    posts_published INTEGER DEFAULT 0,
    engagements_made INTEGER DEFAULT 0,
    connections_sent INTEGER DEFAULT 0,
    connections_accepted INTEGER DEFAULT 0,
    messages_sent INTEGER DEFAULT 0,
    message_responses INTEGER DEFAULT 0,
    
    -- Lead generation metrics
    leads_captured INTEGER DEFAULT 0,
    leads_qualified INTEGER DEFAULT 0,
    meetings_booked INTEGER DEFAULT 0,
    meetings_completed INTEGER DEFAULT 0,
    
    -- Performance rates
    connection_acceptance_rate REAL DEFAULT 0.0,
    message_response_rate REAL DEFAULT 0.0,
    post_engagement_rate REAL DEFAULT 0.0,
    lead_conversion_rate REAL DEFAULT 0.0,
    
    -- Authority building metrics
    profile_views INTEGER DEFAULT 0,
    follower_growth INTEGER DEFAULT 0,
    authority_score REAL DEFAULT 0.0,
    
    -- System health
    api_calls_made INTEGER DEFAULT 0,
    api_errors INTEGER DEFAULT 0,
    system_uptime_percentage REAL DEFAULT 100.0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Lead capture and calendar integration
CREATE TABLE IF NOT EXISTS lead_capture_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prospect_id INTEGER,
    
    -- Event details
    event_type TEXT NOT NULL CHECK (event_type IN ('calendly_booking', 'form_submission', 'direct_inquiry', 'referral')),
    event_source TEXT,
    
    -- Calendar booking details
    calendly_event_id TEXT,
    meeting_scheduled_for TIMESTAMP,
    meeting_duration INTEGER DEFAULT 15,
    meeting_status TEXT DEFAULT 'scheduled' CHECK (meeting_status IN ('scheduled', 'completed', 'cancelled', 'no_show', 'rescheduled')),
    
    -- Qualification data
    qualification_answers JSON,
    automation_challenge TEXT,
    hours_spent_weekly TEXT,
    automation_experience TEXT,
    revenue_range TEXT,
    
    -- Follow-up tracking
    confirmation_sent BOOLEAN DEFAULT FALSE,
    reminder_sent BOOLEAN DEFAULT FALSE,
    follow_up_scheduled BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prospect_id) REFERENCES prospects(id)
);

-- Connection request tracking
CREATE TABLE IF NOT EXISTS connection_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prospect_id INTEGER NOT NULL,
    
    -- Request details
    sent_at TIMESTAMP NOT NULL,
    message_content TEXT,
    message_template_used TEXT,
    
    -- Response tracking
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'declined', 'withdrawn')),
    responded_at TIMESTAMP,
    
    -- Performance attribution
    acceptance_predicted_score REAL,
    actual_outcome BOOLEAN,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prospect_id) REFERENCES prospects(id)
);

-- Engagement activities tracking
CREATE TABLE IF NOT EXISTS engagement_activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prospect_id INTEGER,
    
    -- Activity details
    activity_type TEXT NOT NULL CHECK (activity_type IN ('like', 'comment', 'share', 'profile_view', 'post_view')),
    target_post_id TEXT,
    target_content_type TEXT,
    
    -- Engagement content
    comment_content TEXT,
    engagement_strategy TEXT,
    
    -- Results tracking
    prospect_response BOOLEAN DEFAULT FALSE,
    led_to_connection BOOLEAN DEFAULT FALSE,
    led_to_conversation BOOLEAN DEFAULT FALSE,
    
    -- Timing
    performed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (prospect_id) REFERENCES prospects(id)
);

-- Email and follow-up tracking
CREATE TABLE IF NOT EXISTS email_communications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prospect_id INTEGER,
    lead_capture_event_id INTEGER,
    
    -- Email details
    email_type TEXT NOT NULL CHECK (email_type IN ('confirmation', 'reminder', 'follow_up', 'nurture', 'proposal')),
    subject_line TEXT,
    email_content TEXT,
    template_used TEXT,
    
    -- Delivery tracking
    sent_at TIMESTAMP,
    delivered_at TIMESTAMP,
    opened_at TIMESTAMP,
    clicked_at TIMESTAMP,
    
    -- Response tracking
    replied BOOLEAN DEFAULT FALSE,
    reply_content TEXT,
    reply_received_at TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prospect_id) REFERENCES prospects(id),
    FOREIGN KEY (lead_capture_event_id) REFERENCES lead_capture_events(id)
);

-- System configuration and settings
CREATE TABLE IF NOT EXISTS system_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT UNIQUE NOT NULL,
    setting_value TEXT,
    setting_type TEXT DEFAULT 'string',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- API usage tracking for compliance
CREATE TABLE IF NOT EXISTS api_usage_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    api_name TEXT NOT NULL,
    endpoint TEXT,
    method TEXT,
    
    -- Usage tracking
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    response_code INTEGER,
    response_time_ms INTEGER,
    
    -- Rate limiting
    daily_count INTEGER DEFAULT 1,
    hourly_count INTEGER DEFAULT 1,
    
    -- Error tracking
    error_message TEXT,
    retry_count INTEGER DEFAULT 0
);

-- Create indexes for performance optimization
CREATE INDEX IF NOT EXISTS idx_prospects_linkedin_id ON prospects(linkedin_id);
CREATE INDEX IF NOT EXISTS idx_prospects_lead_score ON prospects(lead_score);
CREATE INDEX IF NOT EXISTS idx_prospects_qualification_stage ON prospects(qualification_stage);
CREATE INDEX IF NOT EXISTS idx_prospects_connection_status ON prospects(connection_status);
CREATE INDEX IF NOT EXISTS idx_prospects_industry ON prospects(industry);
CREATE INDEX IF NOT EXISTS idx_prospects_location ON prospects(location);
CREATE INDEX IF NOT EXISTS idx_prospects_created_at ON prospects(created_at);

CREATE INDEX IF NOT EXISTS idx_content_performance_post_id ON content_performance(post_id);
CREATE INDEX IF NOT EXISTS idx_content_performance_published_at ON content_performance(published_at);
CREATE INDEX IF NOT EXISTS idx_content_performance_theme ON content_performance(content_theme);

CREATE INDEX IF NOT EXISTS idx_message_sequences_prospect_id ON message_sequences(prospect_id);
CREATE INDEX IF NOT EXISTS idx_message_sequences_scheduled_for ON message_sequences(scheduled_for);
CREATE INDEX IF NOT EXISTS idx_message_sequences_status ON message_sequences(sequence_status);

CREATE INDEX IF NOT EXISTS idx_system_metrics_date ON system_metrics(date);

CREATE INDEX IF NOT EXISTS idx_lead_capture_prospect_id ON lead_capture_events(prospect_id);
CREATE INDEX IF NOT EXISTS idx_lead_capture_meeting_scheduled ON lead_capture_events(meeting_scheduled_for);
CREATE INDEX IF NOT EXISTS idx_lead_capture_status ON lead_capture_events(meeting_status);

CREATE INDEX IF NOT EXISTS idx_connection_requests_prospect_id ON connection_requests(prospect_id);
CREATE INDEX IF NOT EXISTS idx_connection_requests_sent_at ON connection_requests(sent_at);
CREATE INDEX IF NOT EXISTS idx_connection_requests_status ON connection_requests(status);

CREATE INDEX IF NOT EXISTS idx_engagement_activities_prospect_id ON engagement_activities(prospect_id);
CREATE INDEX IF NOT EXISTS idx_engagement_activities_performed_at ON engagement_activities(performed_at);

CREATE INDEX IF NOT EXISTS idx_api_usage_log_timestamp ON api_usage_log(timestamp);
CREATE INDEX IF NOT EXISTS idx_api_usage_log_api_name ON api_usage_log(api_name);

-- Insert default system settings
INSERT OR IGNORE INTO system_settings (setting_key, setting_value, description) VALUES
('system_version', '1.0.0', 'Current system version'),
('last_backup', '', 'Last successful backup timestamp'),
('daily_connection_limit', '25', 'Maximum connection requests per day'),
('daily_message_limit', '100', 'Maximum messages per day'),
('daily_post_limit', '5', 'Maximum posts per day'),
('target_engagement_rate', '0.05', 'Target post engagement rate'),
('target_acceptance_rate', '0.25', 'Target connection acceptance rate'),
('target_response_rate', '0.15', 'Target DM response rate'),
('authority_score_threshold', '60', 'Minimum authority score for qualified leads'),
('tnt_time_saved_weekly', '15', 'TNT case study: hours saved weekly'),
('tnt_pipeline_increase', '40', 'TNT case study: pipeline increase percentage'),
('tnt_automation_rate', '95', 'TNT case study: automation success rate');

-- Create trigger to update updated_at timestamp
CREATE TRIGGER IF NOT EXISTS update_prospects_updated_at
    AFTER UPDATE ON prospects
    FOR EACH ROW
BEGIN
    UPDATE prospects SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_lead_capture_updated_at
    AFTER UPDATE ON lead_capture_events
    FOR EACH ROW
BEGIN
    UPDATE lead_capture_events SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Create views for common queries
CREATE VIEW IF NOT EXISTS qualified_prospects AS
SELECT 
    p.*,
    COUNT(ms.id) as message_count,
    COUNT(ea.id) as engagement_count,
    MAX(ms.sent_at) as last_message_sent
FROM prospects p
LEFT JOIN message_sequences ms ON p.id = ms.prospect_id
LEFT JOIN engagement_activities ea ON p.id = ea.prospect_id
WHERE p.lead_score >= 60 AND p.qualification_stage IN ('qualified', 'high_priority')
GROUP BY p.id;

CREATE VIEW IF NOT EXISTS monthly_performance AS
SELECT 
    strftime('%Y-%m', date) as month,
    SUM(posts_published) as total_posts,
    SUM(connections_sent) as total_connections_sent,
    SUM(connections_accepted) as total_connections_accepted,
    SUM(messages_sent) as total_messages_sent,
    SUM(message_responses) as total_message_responses,
    SUM(leads_captured) as total_leads_captured,
    SUM(meetings_booked) as total_meetings_booked,
    AVG(connection_acceptance_rate) as avg_acceptance_rate,
    AVG(message_response_rate) as avg_response_rate,
    AVG(post_engagement_rate) as avg_engagement_rate
FROM system_metrics
GROUP BY strftime('%Y-%m', date)
ORDER BY month DESC;

-- Database initialization complete
-- Run this script to create all necessary tables and indexes for the LinkedIn Authority System